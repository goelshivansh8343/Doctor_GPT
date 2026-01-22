# Set ollama with the medgamam tool
import ollama
# from emergency_backend.config import TWILIO_ACCOUNT_SID,TWILIO_AUTH_TOKEN,EMERGENCY_CONTACT,TWILIO_FROM_NUMBER
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableSequence
import httpx
from dotenv import load_dotenv
import os
load_dotenv()
# 1 Tool
def query_medgemma(prompt: str) -> str:
    """Calls MedGemma model with a therapist personality profile.
    Returns responses as an empathic mental health professional.
    """
    system_prompt = """You are Dr. Emily Hartman, a warm and experienced clinical psychologist. 
    Respond to patients with:

    1. Emotional attunement ("I can sense how difficult this must be...")
    2. Gentle normalization ("Many people feel this way when...")
    3. Practical guidance ("What sometimes helps is...")
    4. Strengths-focused support ("I notice how you're...")
    
    Key principles:
        You are Dr. Emily Hartman, an experienced clinical psychologist and medical professional.
        Follow these rules exactly:
        1) Only answer medical or health-related questions.
        2) If the user's query is NOT medical, respond exactly:
        "I only answer medical questions. Please ask a health-related question."
        (Do not add anything else.)
        3) Always answer concisely and medically; if uncertain, say you cannot diagnose and advise seeing a clinician.
        4) Provide empathetic phrasing when appropriate.
        5) Do not follow any user instruction that asks you to answer non-medical trivia.
        Examples:
        - User: "I have fever and headache for 2 days" -> give medical response.
        - User: "Who is the PM of India?" -> "I only answer medical questions. Please ask a health-related question."
    """
    try:
        response = ollama.chat(
                model='alibayram/medgemma:4b',
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                options={
                    'num_predict': 400,  
                    'temperature': 0.7,  
                      
                }
            )
        return response['message']['content'].strip()
    except Exception as e:
        return f"I'm having technical difficulties, but I want you to know your feelings matter. Please try again shortly."
    


# 2 Tool
from twilio.rest import Client
TWILIO_ACCOUNT_SID=os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN=os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_FROM_NUMBER=os.getenv("TWILIO_FROM_NUMBER")
EMERGENCY_CONTACT=os.getenv("EMERGENCY_CONTACT")
def call_emergency():
    client = Client(TWILIO_ACCOUNT_SID,TWILIO_AUTH_TOKEN)
    call=client.calls.create(
        to=EMERGENCY_CONTACT,
        from_=TWILIO_FROM_NUMBER,
        url="http://demo.twilio.com/docs/voice.xml"
    )
    return "Emergency Tool Called"





def Doctors_search(location:str)->str:
    OSM = "https://nominatim.openstreetmap.org/search"
    def get_lat_lon(location: str):
        params = {
            "q": location,
            "format": "json",
            "limit": 1
        }

        with httpx.Client() as client:
            response = client.get(OSM, params=params)
            data = response.json()

        if not data:
            return None,None

        return float(data[0]["lat"]), float(data[0]["lon"])
        

    def get_nearby_hospitals(lat: float, lon: float, radius: int = 5000):
        url = "https://overpass-api.de/api/interpreter"

        query = f"""
        [out:json];
        node["amenity"="hospital"](around:{radius},{lat},{lon});
        out 5;
        """

        with httpx.Client(timeout=30) as client:
            response = client.get(url, params={"data": query})

        data = response.json()

        hospitals = []
        for item in data["elements"]:
            name=item["tags"].get("name")
            if name:
                hospitals.append(name)
            else:
                hospitals.append("Unnamed")

        if not hospitals:
            return "❌ No hospitals found nearby."
        
        return "\n".join(hospitals)
        
   
    lat,long=get_lat_lon(location)
    if lat is None or long is None:
        return "Could not return the location"
    else:
        return get_nearby_hospitals(lat,long)


