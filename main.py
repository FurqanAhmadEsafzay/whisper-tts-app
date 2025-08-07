from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
import shutil
import os
from whisper_utils import transcribe_urdu, translate_urdu_to_english
from pydub import AudioSegment
from gtts import gTTS
import uuid

app = FastAPI(title="Whisper Urdu → English TTS")

UPLOAD_DIR = "audios"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

CHUNK_LENGTH_MS = 30 * 1000

def split_audio(path, chunk_length_ms=CHUNK_LENGTH_MS):
    audio = AudioSegment.from_file(path)
    chunks = []
    total_length = len(audio)
    for i in range(0, total_length, chunk_length_ms):
        chunk = audio[i:i + chunk_length_ms]
        chunk_path = f"{path}_chunk_{i//chunk_length_ms}.wav"
        chunk.export(chunk_path, format="wav")
        chunks.append(chunk_path)
    return chunks

@app.post("/urdu-audio-to-english-tts")
async def urdu_audio_to_english_tts(file: UploadFile = File(...)):
    file_location = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # Step 1: Split audio
        chunk_paths = split_audio(file_location)

        # Step 2: Urdu transcription
        urdu_transcript = ""
        for chunk_path in chunk_paths:
            result = transcribe_urdu(chunk_path)
            urdu_transcript += result["text"] + " "
            os.remove(chunk_path)

        urdu_transcript = urdu_transcript.strip()

        # Step 3: English translation using Whisper
        english_translation = translate_urdu_to_english(file_location)["text"]

        # Step 4: English TTS
        tts = gTTS(text=english_translation, lang='en')
        audio_filename = f"{uuid.uuid4().hex}_translated_tts.mp3"
        audio_path = os.path.join(OUTPUT_DIR, audio_filename)
        tts.save(audio_path)

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)
    finally:
        os.remove(file_location)

    return {
        "urdu_transcription": urdu_transcript,
        "english_translation": english_translation,
        "tts_audio_url": f"/download_audio/{audio_filename}"
    }

@app.get("/download_audio/{filename}")
async def download_audio(filename: str):
    file_path = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="audio/mpeg", filename=filename)
    return JSONResponse(content={"error": "File not found"}, status_code=404)






