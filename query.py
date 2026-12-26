import os
from dotenv import load_dotenv
from pinecone import Pinecone
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.core import VectorStoreIndex, Settings
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.llms.cohere import Cohere
import gradio as gr

load_dotenv()

Settings.embed_model = CohereEmbedding(
    api_key=os.getenv("COHERE_API_KEY"),
    model_name="embed-english-v3.0",
    input_type="search_query",
)

Settings.llm = Cohere(api_key=os.getenv("COHERE_API_KEY"), model="command-r-plus-08-2024")



pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
pinecone_index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))
vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
index = VectorStoreIndex.from_vector_store(vector_store=vector_store)

query_engine = index.as_query_engine(
    similarity_top_k=2,
    system_prompt="You are a helpful assistant. Always answer in Hebrew based only on the provided context."
)

def ask(question):
    response = query_engine.query(question + " Answer in Hebrew.")
    return str(response)


demo = gr.Interface(
    fn=ask, inputs="text", outputs="text", title="RAG Project Assistant"
)
demo.launch()
