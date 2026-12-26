import json
import os
from dotenv import load_dotenv
from llama_index.core import Settings, VectorStoreIndex
from llama_index.core.llms import ChatMessage
from llama_index.core.workflow import Event, StartEvent, StopEvent, Workflow, step
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.llms.cohere import Cohere
from llama_index.vector_stores.pinecone import PineconeVectorStore
from pinecone import Pinecone
from pydantic import BaseModel, Field

load_dotenv()

Settings.embed_model = CohereEmbedding(
    api_key=os.getenv("COHERE_API_KEY"),
    model_name="embed-english-v3.0",
)
Settings.llm = Cohere(
    api_key=os.getenv("COHERE_API_KEY"),
    model="command-r-plus-08-2024",
)

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
pinecone_index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))
vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
index = VectorStoreIndex.from_vector_store(vector_store=vector_store)



class ExtractedItem(BaseModel):
    name: str = Field(description="שם הפריט, הכלי או הכלל")
    category: str = Field(description="קטגוריה (למשל: Client, Server, AWS, Rule)")
    description: str = Field(description="הסבר קצר בעברית")
    file_path: str = Field(description="באיזה קובץ או תיקייה זה נמצא")
    used_for: str = Field(description="למה זה משמש")
    notes: str = Field(description="הערות נוספות")


class ExtractionResult(BaseModel):
    items: list[ExtractedItem]

class RoutedEvent(Event):
    query: str
    route: str 


class RagEvent(Event):
    query: str
    nodes: list


class ExtractEvent(Event):
    query: str
    nodes: list


class RouterWorkflow(Workflow):

    @step
    async def route(self, ev: StartEvent) -> RoutedEvent:
        query = ev.get("query")
        prompt = (
            "Classify the user's request into ONE word only:\n"
            "- Reply 'extract' if the user asks for a list, structured data, JSON, table, or to extract items/rules/technologies.\n"
            "- Reply 'rag' for any normal question seeking an explanation.\n\n"
            f"User request: {query}\nAnswer (one word only):"
        )
        response = Settings.llm.chat([ChatMessage(role="user", content=prompt)])
        decision = str(response).lower()
        route = "extract" if "extract" in decision else "rag"
        return RoutedEvent(query=query, route=route)

    @step
    async def retrieve(self, ev: RoutedEvent) -> RagEvent | ExtractEvent | StopEvent:
        retriever = index.as_retriever(similarity_top_k=3)
        nodes = retriever.retrieve(ev.query)

        print("ROUTE:", ev.route)
        print("NODES FOUND:", len(nodes))
        print("TOP SCORE:", nodes[0].score if nodes else "NO NODES")

        if not nodes or nodes[0].score < 0.21:
            return StopEvent(result="לא נמצא מידע רלוונטי בקבצים לשאלה זו.")

        if ev.route == "extract":
            return ExtractEvent(query=ev.query, nodes=nodes)
        else:
            return RagEvent(query=ev.query, nodes=nodes)


    @step
    async def synthesize(self, ev: RagEvent) -> StopEvent:
        context = "\n\n".join([n.text for n in ev.nodes])
        prompt = f"Context:\n{context}\n\nQuestion: {ev.query}\nAnswer in Hebrew based ONLY on the context above."
        response = Settings.llm.chat([ChatMessage(role="user", content=prompt)])
        return StopEvent(result=str(response))

    @step
    async def extract(self, ev: ExtractEvent) -> StopEvent:
        import json

        # קריאה מתוך הקובץ המוכן שיצרנו מראש
        with open("extracted_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)

        prompt = f"""
        Based ONLY on the following extracted structured JSON data from all project files, answer the user's question.
        Note: The JSON keys are in English ("decisions", "rules", "warnings"), and the user may ask in Hebrew.
        Include all relevant items from the JSON in your response (translate the values to Hebrew if asked in Hebrew, or keep them as is).
        Return ONLY a clean, valid JSON response.

        Structured Data:
        {json.dumps(data, ensure_ascii=False, indent=2)}

        Question: {ev.query}
        """
       
        response = Settings.llm.chat([ChatMessage(role="user", content=prompt)])
        return StopEvent(result=response.message.content)


# --- חיבור ל-Gradio ---
import gradio as gr

wf = RouterWorkflow(timeout=60, verbose=True)


async def run_workflow(query):
    if not query.strip():
        return "נא להקליד שאלה."
    result = await wf.run(query=query)
    return str(result)


demo = gr.Interface(
    fn=run_workflow,
    inputs=gr.Textbox(label="שאלה"),
    outputs=gr.Textbox(label="תשובה", lines=15),
    title="Router RAG Workflow",
)

if __name__ == "__main__":
    demo.launch()