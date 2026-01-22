from gtts import gTTS
import os
import platform
import subprocess
from playsound import playsound


def text_to_speech(text, output_path):
    # Generate MP3 using gTTS
    tts = gTTS(text, lang='en', slow=False)
    tts.save(output_path)

    os_name = platform.system()
    if os_name == "Windows":
        try:
            playsound(output_path)
        except Exception as e:
            print("Error playing audio:", e)

