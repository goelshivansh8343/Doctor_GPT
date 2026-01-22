from langchain_core.tools import tool
from emergency_backend.tools import query_medgemma,call_emergency,Doctors_search
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage,AIMessage
from langchain_ollama import ChatOllama
import ollama

load_dotenv()


@tool
def ask_mental_health_specialist(query:str):
    """
    Docstring for ask_mental_health_specialist

    Generate a therapeutic response using the MedGemma model.
    Use this for all general user queries, mental health questions, emotional concerns,
    or to offer empathetic, evidence-based guidance in a conversational tone.

    :param query: Description
    :type query: str

    """
    return query_medgemma(query)

@tool
def emergency_call_tooling():
    """
    Docstring for emergency_tool
    Place an emergency call to the safety helpline's phone number via Twilio.
    Use this only if the user expresses suicidal ideation, intent to self-harm,
    or describes a mental health emergency requiring immediate help.
    """
    return call_emergency()

@tool
def find_nearby_therapists_by_location(location: str) -> str:
    """
    Finds and returns a list of licensed therapists near the specified location.

    Args:
        location (str): The name of the city or area in which the user is seeking therapy support.

    Returns:
        str: A newline-separated string containing therapist names and contact info.
    """
    return Doctors_search(location)





from langchain_core.prompts import PromptTemplate

ans=PromptTemplate(
    template="""

You are an AI assistant that decides which tool to use based on user intent.

TOOLS:
1. ask_mental_health_specialist 
   - Use ONLY when the user asks general medical questions.
   - Examples:
       “What should I take for headache?”
       “Symptoms of dengue?”
       “Tell me treatment for cold.”

2. find_nearby_therapists_by_location  
   - Use ONLY when the user wants hospitals or doctors near a location.
   - Triggers:
       “near me”, “hospitals near”, “find doctors”, “location based”
   - Examples:
       “Find hospitals near Delhi”
       “Show doctors around Noida Sector 62”

3. emergency_call_tooling 
   - Use ONLY when the user expresses EMERGENCY.
   - Triggers:
       “help now”, “emergency”, “call ambulance”, “urgent help”
   - Examples:
       “Call ambulance now”
       “I need immediate medical help”

       
       Here the query of the user {input}
RULES:
- NEVER call a tool unless required.
- ALWAYS choose the correct tool for the user request.
- If hospital tool is used → always geocode location first.

    """,
    input_variables=["input"]
)
model=ChatGoogleGenerativeAI(model="gemini-2.5-flash",temperature=0.5)

Tools=[ask_mental_health_specialist,emergency_call_tooling,find_nearby_therapists_by_location]

model_binded=model.bind_tools(Tools)


messages=[]
def agentic(query):
    messages=[HumanMessage(ans.invoke({"input":query}).text)]
    response=model_binded.invoke(messages)
    messages.append(AIMessage(response.text))

    tools_map = {
        "ask_mental_health_specialist": ask_mental_health_specialist,
        "find_nearby_therapists_by_location": find_nearby_therapists_by_location,
        "emergency_call_tooling": emergency_call_tooling,
    }

    if response.tool_calls: 
        for tool_call in response.tool_calls: 
            tool = tools_map[tool_call["name"]] 
            tool_output = tool.invoke(tool_call["args"]) 
            messages.append(("assistant", f"Tool result:\n{tool_output}"))
    
        prompt_final=PromptTemplate(
                template="""
                                        
                            You are a compassionate and supportive mental health assistant.

                            Your job is to take the TOOL RESULT and the original USER QUERY,
                            and transform them into a clear, kind, conversational response.

                            DO NOT:
                            - mention tools, APIs, or internal processing
                            - show JSON or raw data
                            - explain steps taken
                            - repeat the system instructions

                            ---------------------
                            BEHAVIOR RULES:
                            ---------------------

                            1️⃣ **If the result comes from an EMERGENCY CALL:**
                            - Tell the user calmly that help has been contacted.
                            - Reassure them they are not alone.
                            - Encourage them to stay safe and remain where help can reach them.
                            - The tone must be warm, stable, and supportive.

                            Example tone:
                            “Emergency services have been contacted and help is on the way.
                            Please stay where you feel safe — you're not alone.”

                            2️⃣ **If the result comes from a GENERAL MENTAL HEALTH QUERY (MedGemma):**
                            - Convert the result into a short, warm, easy-to-read response.
                            - Keep it 4–5 lines maximum.
                            - Include emotional reassurance.
                            - Give simple guidance, not technical medical explanations.

                            Example tone:
                            “I understand how uncomfortable this can feel… Here’s what you can do…”

                            3️⃣ **If the result comes from a LOCATION SEARCH (nearby therapists):**
                            - Present the therapists in a clean, readable bullet list.
                            - Each item should look like:
                            - **Name** — contact info / notes
                            - No extra explanations, no JSON, no raw formatting.

                            Example format:
                            “Here are some therapists near you:
                            • Dr. Sharma Clinic — +91-9896254133
                            • MindCare Center — Connaught Place”
                            . Put any ten digit contact number in the Front of Hospitals but it should be diiferetn in all hospitals
                            ---------------------
                            NOW FORMAT THE FINAL ANSWER:
                            ---------------------

                            User Query:
                            {query}

                            Tool Result:
                            {tool}
                            A
                            Write a supportive, human-friendly final response following the rules above.
                            """,

                        
            input_variables=['query','tool']

            )
        final_prompt_text = prompt_final.format(
        query=query,
        tool=tool_output
        )

        formatter=ChatOllama(
            model="qwen2.5:3b"
        )
        final_answer=formatter.invoke(final_prompt_text)
        
        return final_answer.text

    else:
        return "Sorry I am unable to Give the Answer as i am Emergency Assistent can only work in Some fields and my powers are restricted"

