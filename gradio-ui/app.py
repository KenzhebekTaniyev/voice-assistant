import os, base64
import gradio as gr
import requests
import torch
import whisper
from gtts import gTTS
from tempfile import NamedTemporaryFile
# from dotenv import load_dotenv

# # Load env
# load_dotenv()
BACKEND_URL = os.getenv("RAG_BACKEND_URL", "http://rag_service:8001/query")

# Load Whisper
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print("🔧 Whisper on", DEVICE)
model = whisper.load_model("base", device=DEVICE)

def text_chat_fn(user_message, history):
    """Tab 1: pure text chat"""
    if not user_message:
        return history, history
    resp = requests.post(BACKEND_URL, json={"question": user_message})
    answer = resp.json().get("answer", "❌ No answer.") if resp.ok else "⚠️ RAG error"
    history = history + [(user_message, answer)]
    return history, history

def voice_chat_fn(_, audio):
    """Tab 2: record once, return autoplaying audio answer"""
    if audio is None:
        return ""
    # 1. STT
    txt = model.transcribe(audio)["text"]
    # 2. RAG
    resp = requests.post(BACKEND_URL, json={"question": txt})
    answer = resp.json().get("answer", "❌ No answer.") if resp.ok else "⚠️ RAG error"
    # 3. TTS
    tts = gTTS(answer, lang="en")
    tmp = NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(tmp.name)
    # 4. load & b64
    b = base64.b64encode(open(tmp.name,"rb").read()).decode()
    # 5. one‑shot autoplay
    html = f'<audio autoplay src="data:audio/mp3;base64,{b}"></audio>'
    return html

with gr.Blocks(css=".gradio-container {max-width:800px;margin:auto}") as demo:
    gr.Markdown("## 💬 RAG Chat — Text or Click for Voice")
    with gr.Tabs():
        with gr.TabItem("Text Chat"):
            text_input = gr.Textbox(label="Your message", placeholder="Type here…")
            text_chat = gr.Chatbot()
            state = gr.State([]) 
            text_input.submit(text_chat_fn, [text_input, state], [text_chat, state])
        with gr.TabItem("Voice Chat"):
            gr.Markdown("Tap **Record**, speak, then wait for the answer.")
            audio_in = gr.Audio(sources=["microphone"], type="filepath", recording=True)
            html_out = gr.HTML()
            # dummy textbox to bind a button (we ignore text)
            dummy = gr.Textbox(visible=False)
            audio_button = gr.Button("Send Voice")
            audio_button.click(voice_chat_fn, [dummy, audio_in], html_out)

demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
