from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS,Chroma
from dotenv import load_dotenv


DATAPATH='data/'
def load_pdf(data):
    docs=DirectoryLoader(
        data,
        glob="*pdf",
        loader_cls=PyPDFLoader
    )
    document=docs.load()
    return document

documents=load_pdf(data=DATAPATH)
print(len(documents))

def create_chunks(docs):
    splitter=RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks=splitter.split_documents(docs)
    return chunks

chunk=create_chunks(docs=documents)
print(len(chunk))


def get_embedding_Model():
    model=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return model


embedding_model=get_embedding_Model()

def store_embedding(chunk):
    FAISS_PATH='Vector_Store/Db_FAISS'
    db=FAISS.from_documents(chunk,embedding_model)
    db.save_local(FAISS_PATH)


store_embedding(chunk)

