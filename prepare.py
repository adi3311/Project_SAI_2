import os 
from dotenv import load_dotenv
load_dotenv()
from pinecone import Pinecone
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.core import StorageContext, VectorStoreIndex, Settings


#LODING

from llama_index.core import SimpleDirectoryReader

reader = SimpleDirectoryReader(input_dir="kiro-steering")
documents = reader.load_data()
print (len(documents))

#Chunking

from llama_index.core.node_parser import SentenceSplitter

node_parser = SentenceSplitter(chunk_size=500, chunk_overlap=20)

nodes = node_parser.get_nodes_from_documents(
   documents=documents, show_progress=False
)
print (len(nodes))

#Embedding

COHERE_API_KEY=os.getenv("COHERE_API_KEY")

from llama_index.embeddings.cohere import CohereEmbedding

# with input_typ='search_query'
embed_model = CohereEmbedding(
    api_key=COHERE_API_KEY,
    model_name="embed-english-v3.0",
    input_type="search_document",
)
texts=[(node.get_content())for node in nodes]
embeddings = embed_model.get_text_embedding_batch(texts)

print(len(embeddings))
print(embeddings[:5])


#VecotrStoreIndex
Settings.embed_model = embed_model
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
pinecone_index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))
vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
storage_context = StorageContext.from_defaults(vector_store=vector_store)
index = VectorStoreIndex(nodes, storage_context=storage_context)
print("Done!")
