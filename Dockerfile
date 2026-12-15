FROM pytorch/pytorch:2.4.1-cuda12.1-cudnn9-runtime

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH="/app/Spark-TTS:${PYTHONPATH}" \
    MODEL_DIR="/app/pretrained_models/Khmer-Spark-TTS"

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    git ffmpeg libsndfile1 && rm -rf /var/lib/apt/lists/*

RUN git clone --depth 1 https://github.com/SparkAudio/Spark-TTS.git /app/Spark-TTS

RUN python -c "import torch; print(f'torch=={torch.__version__.split(\"+\")[0]}')" > /tmp/constraints.txt && \
    grep -vE '^(torch|torchaudio|torchvision|gradio)' /app/Spark-TTS/requirements.txt > /tmp/spark_reqs.txt && \
    pip install --no-cache-dir -c /tmp/constraints.txt -r /tmp/spark_reqs.txt && \
    pip install --no-cache-dir -c /tmp/constraints.txt \
        fastapi==0.115.0 uvicorn==0.30.6 python-multipart soundfile && \
    rm -f /tmp/constraints.txt /tmp/spark_reqs.txt

COPY src/api /app/src/api 

COPY src/web /app/src/web

EXPOSE 8000

CMD ["uvicorn", "app:src.api.app", "--host", "0.0.0.0", "--port", "8000"]