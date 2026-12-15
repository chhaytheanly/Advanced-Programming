from fastapi import FastAPI, Form, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from typing import Optional
from src.api.config import MODEL_DIR, device, model, DEVICE_ID
import os
import io
import tempfile
import torch
from soundfile import sf

app = FastAPI(title="Khmer Spark-TTS API")

@app.get("/")
def serve_ui():
    return FileResponse("/app/src/web/index.html")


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