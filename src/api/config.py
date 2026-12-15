import io
import os
import sys
import tempfile
from typing import Optional

import soundfile as sf
import torch

# System Repo
sys.path.append("/app/Spark-TTS")
from cli.SparkTTS import SparkTTS

MODEL_DIR = os.getenv("MODEL_DIR", "/app/pretrained_models/Khmer-Spark-TTS")
DEVICE_ID = int(os.getenv("DEVICE_ID", "0"))

device = torch.device(f"cuda:{DEVICE_ID}" if torch.cuda.is_available() else "cpu")
print(f"Loading Spark-TTS from {MODEL_DIR} on {device}...")

model = SparkTTS(MODEL_DIR, device)
print("Model loaded successfully.")