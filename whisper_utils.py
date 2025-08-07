import whisper

model = whisper.load_model("small")  # or small/medium/large

def transcribe_urdu(audio_path):
    result = model.transcribe(audio_path, language='ur')
    return {"text": result["text"]}

def translate_urdu_to_english(audio_path):
    result = model.transcribe(audio_path, task='translate')  # translates to English
    return {"text": result["text"]}
