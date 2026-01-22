from vision_backend.voice_of_user import convert_speech_text
from vision_backend.brain import encode_image,get_response
from vision_backend.voice_of_doctor import text_to_speech

def brain(image_path):
    encoded=encode_image(image_path)

    query=convert_speech_text()
    ans=get_response(encoded,query)
    text_to_speech(ans.get("Message"),"audio_ans.mp3")
    return ans.get("Message")


