import io
import os
import sys
import tempfile
from typing import Optional

import soundfile as sf
import torch
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, StreamingResponse

# Add cloned Spark-TTS repo to Python path
sys.path.append("/app/Spark-TTS")
from cli.SparkTTS import SparkTTS

MODEL_DIR = os.getenv("MODEL_DIR", "/app/pretrained_models/Khmer-Spark-TTS")
DEVICE_ID = int(os.getenv("DEVICE_ID", "0"))

device = torch.device(f"cuda:{DEVICE_ID}" if torch.cuda.is_available() else "cpu")
print(f"Loading Spark-TTS from {MODEL_DIR} on {device}...")
model = SparkTTS(MODEL_DIR, device)

app = FastAPI(title="Khmer Spark-TTS API")


@app.get("/")
def serve_ui():
    return FileResponse("/app/index.html")


@app.get("/health")
def health():
    return {"status": "ok", "device": str(device), "model_dir": MODEL_DIR}


@app.post("/tts")
async def text_to_speech(
    text: str = Form(...),
    gender: Optional[str] = Form(None),
    pitch: Optional[str] = Form("moderate"),
    speed: Optional[str] = Form("moderate"),
    prompt_text: Optional[str] = Form(None),
    prompt_audio: Optional[UploadFile] = File(None),
):
    if not text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    temp_audio_path = None
    try:
        if prompt_audio is not None:
            suffix = os.path.splitext(prompt_audio.filename or ".wav")[1] or ".wav"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(await prompt_audio.read())
                temp_audio_path = tmp.name

        with torch.no_grad():
            wav = model.inference(
                text=text,
                prompt_speech_path=temp_audio_path,
                prompt_text=prompt_text if prompt_text else None,
                gender=gender if not temp_audio_path else None,
                pitch=pitch if not temp_audio_path else None,
                speed=speed if not temp_audio_path else None,
            )

        buffer = io.BytesIO()
        sf.write(buffer, wav, samplerate=16000, format="WAV")
        buffer.seek(0)
        return StreamingResponse(buffer, media_type="audio/wav")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_audio_path and os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)