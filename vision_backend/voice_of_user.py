# implementing the voice of the user for recording as well as well as converting use ffmpg
import speech_recognition as sr
from io import BytesIO
import os
from dotenv import load_dotenv
from groq import Groq
from pydub import AudioSegment
from dotenv import load_dotenv

load_dotenv()




# sppech to text model
def convert_speech_text():

    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    transcription = client.audio.transcriptions.create(
        model="whisper-large-v3",
        file=open("audio.mp3",'rb'),
        language="en"
    )

    return transcription.text

