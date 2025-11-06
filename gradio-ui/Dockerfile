FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies for Whisper and PyTorch with CUDA support
RUN apt-get update && \
    apt-get install -y ffmpeg git curl build-essential && \
    rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy your app code
COPY app.py ./

# Expose Gradio port
EXPOSE 7860

# Start your Gradio app
CMD ["python", "app.py"]
