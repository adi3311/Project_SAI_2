import os
from dotenv import load_dotenv
from llama_index.core import Settings, VectorStoreIndex
from llama_index.core.workflow import Event, StartEvent, StopEvent, Workflow, step
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.llms.cohere import Cohere
from llama_index.vector_stores.pinecone import PineconeVectorStore
from pinecone import Pinecone
from llama_index.core.llms import ChatMessage

load_dotenv()

Settings.embed_model = CohereEmbedding(
    api_key=os.getenv("COHERE_API_KEY"),
    model_name="embed-english-v3.0",
)
Settings.llm = Cohere(
    api_key=os.getenv("COHERE_API_KEY"),
    model="command-r-plus-08-2024",
)

class RetrievedEvent(Event):
    query: str
    nodes: list


class RAGWorkflow(Workflow):
    @step
    async def retrieve(self, ev: StartEvent) -> RetrievedEvent | StopEvent:
        query = ev.get("query")
        retriever = index.as_retriever(similarity_top_k=2)
        nodes = retriever.retrieve(query)

        # בדיקת הולידציה (הסנן שלפני ה-LLM!)
        if not nodes or nodes[0].score < 0.35:
            return StopEvent(result="לא נמצא מידע רלוונטי בקבצים לשאלה זו.")

        return RetrievedEvent(query=query, nodes=nodes)

    @step
    async def synthesize(self, ev: RetrievedEvent) -> StopEvent:
        context = "\n\n".join([n.text for n in ev.nodes])
        prompt = f"Context:\n{context}\n\nQuestion: {ev.query}\nAnswer in Hebrew based ONLY on the context above."
        response = Settings.llm.chat([ChatMessage(role="user", content=prompt)])
        return StopEvent(result=str(response))

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
pinecone_index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))
vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
index = VectorStoreIndex.from_vector_store(vector_store=vector_store)

import asyncio


async def main():
    w = RAGWorkflow(timeout=30)
    query = input("הכנסי את השאלה שלך: ")
    result = await w.run(query=query)
    print(result)


asyncio.run(main())