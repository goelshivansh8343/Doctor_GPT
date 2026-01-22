from fastapi import FastAPI,HTTPException,UploadFile,File
from pydantic import BaseModel,Field
from Text_backend.memory_collection import doctor_gpt_backend
from emergency_backend.ai_agent import agentic
from fastapi.middleware.cors import CORSMiddleware
from vision_backend.merge import brain
import os

import speech_recognition as sr
from io import BytesIO
import os
from dotenv import load_dotenv
from groq import Groq
from pydub import AudioSegment
from dotenv import load_dotenv

load_dotenv()
AudioSegment.converter = r"C:\ProgramData\chocolatey\lib\ffmpeg\tools\ffmpeg\bin\ffmpeg.exe"

app=FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def record_audio(file_path,timout=2):
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Preparing Microphone")
            recognizer.adjust_for_ambient_noise(source,duration=1)
            audio_data=recognizer.listen(source,timeout=timout,phrase_time_limit=10)
            wav_data=audio_data.get_wav_data()
            audio_segment=AudioSegment.from_wav(BytesIO(wav_data))
            audio_segment.export(file_path,format="mp3",bitrate='128k')
            print("Audio saved sucesfully")
            return {"status":True,"message":"Succesfully_recorded"}
    except Exception as e:
        return {"status":False,"message":"No response from the user"}
    
    



class TextBotValid(BaseModel):
    query:str=Field(...,description="Text Chat Bot")

class EmergencyValid(BaseModel):
    query:str=Field(...,description="Emergency Bot")



@app.post("/Text_Bot")
def TextBot(text:TextBotValid):
    ans=doctor_gpt_backend(text.query)
    print(ans)
    return {"response":ans}


@app.post("/Emergency_Bot")
def EmergencyBot(text:EmergencyValid):
    ans=agentic(text.query)
    print(ans)
    return {"response":ans}


@app.post("/Vision_Bot/Record")
def record():
    ans=record_audio("audio.mp3")
    print(ans)
    return ans

@app.post("/Vision_Bot/Image")
def Image(image:UploadFile=File(...,description="Image Path")):
    print("Endpoint called")
    os.makedirs("uploads",exist_ok=True)
    file_location = f"uploads/{image.filename}"
    with open(file_location, "wb") as f:
        f.write(image.file.read())
    print("Mesage gone to brain")
    ans=brain(file_location)
    print(ans)
    return ans
