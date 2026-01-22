import base64
import os
from dotenv import load_dotenv
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


def encode_image(imagepath):
    with open(imagepath,'rb') as f:
        image_bytes=f.read()
    return base64.b64encode(image_bytes).decode("utf-8")



model = genai.GenerativeModel("gemini-2.5-flash")




def get_response(encoded_image,query):
    response = model.generate_content(
        contents=[
            {
                "role": "user",
                "parts": [
                    "You are a medical assistant. Analyze the image and answer clearly. and give the proper answer in just 3-4 lines aand giveonly in the paragraph do not any special sumbol just paragarpah",
                    {"mime_type": "image/jpeg", "data": encoded_image},
                    query
                ]
            }
        ]
    )
    return {"Message":response.text}


