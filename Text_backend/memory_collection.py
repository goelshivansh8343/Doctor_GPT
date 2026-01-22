from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.runnables import RunnableSequence
from langchain_core.output_parsers import StrOutputParser
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
import time
import threading
import sys
load_dotenv()

model1=ChatGoogleGenerativeAI(model='gemini-2.5-flash',temperature=0.7)
FAISS_PATH='Text_backend/Vector_Store/Db_FAISS'
prompt = PromptTemplate(
    template="""
You are Doctor GPT — a highly accurate, safe, and reliable AI Medical Assistant.

You are given:
1. **User Question:** {user}
2. **Retrieved Medical Context (RAG):** {embedding}
3. **Conversation History:** {history}

================ INSTRUCTIONS ================

Your responsibilities:

1. **Analyze the user query carefully.**
2. **Evaluate the retrieved context** and determine:
   - If it is relevant → USE IT as the primary source of truth.
   - If it is partially relevant → Use it + refine with reliable medical knowledge.
   - If it is irrelevant → Ignore it completely and answer using medical reasoning.
3. **Never hallucinate.** If information is missing or uncertain → clearly state that.
4. Provide:
   - Clear medical explanation  
   - Possible causes  
   - Key symptoms  
   - Risks or warning signs  
   - When to seek medical attention  
   - Treatment guidance (if safe and general)
5. **Always prioritize safety.**  
   - Never provide harmful, experimental, or high-risk instructions.  
   - Make no definitive diagnosis — only provide informational guidance.  
6. Respond in a **precise, concise, and medically responsible tone.**

================ OUTPUT FORMAT ================


Give the answer in simple plain text.
Do NOT use bullet points, stars, arrows, markdown, bold text, or special symbols.
ddress exactly what the user is asking.
Summaries should be short, clear, and to the point.
Write short, clear sentences.
Maximum 10 lines.
Keep it direct and medically accurate.


""",
    input_variables=["user", "embedding", "history"]
)

# For the memeory storage
store={}

model=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
db=FAISS.load_local(FAISS_PATH,model,allow_dangerous_deserialization=True)
parser=StrOutputParser()

def custom_chain(user):
    retriver=db.as_retriever(
    search_type='mmr',
    search_kwargs={"k":3,"lambda_mult":0.4}
    )
    ans=retriver.invoke(user)
    return ans

def get_session_history(id):
    if id not in store:
        store[id]=ChatMessageHistory()
    return store[id]



chain=RunnableSequence(prompt,model1,parser)

history_chain=RunnableWithMessageHistory(
    chain,
    get_session_history,
     input_messages_key="user", 
     history_messages_key="history"
)



def doctor_gpt_backend(user_query):
    embedding_query = custom_chain(user_query)

    out1 = history_chain.invoke(
        {"user": user_query, "embedding": embedding_query},
        config={"configurable": {"session_id": "session123"}},
    )

    return out1


