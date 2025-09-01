# backend/main.py
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv
# ca să putem importa smart_chatbot.py din rădăcină
import sys

# urcă la rădăcina proiectului (un nivel peste backend/)
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))


from smart_chatbot import run_chat, text_to_speech_openai
try:
    from smart_chatbot import generate_image_for_recommendation
except Exception:
    generate_image_for_recommendation = None

load_dotenv()  # citește backend/.env (îl facem la pasul următor)

app = FastAPI(title="Smart Librarian API")


app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


STATIC_DIR = Path(__file__).parent / "static"
AUDIO_DIR = STATIC_DIR / "audio"
IMG_DIR = STATIC_DIR / "images"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
IMG_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

class RecommendRequest(BaseModel):
    query: str
    tts: Optional[bool] = False
    image: Optional[bool] = False

class RecommendResponse(BaseModel):
    answer: str
    audio_url: Optional[str] = None
    image_url: Optional[str] = None

@app.post("/api/recommendations", response_model=RecommendResponse)
def create_recommendation(payload: RecommendRequest):
    if not payload.query or not payload.query.strip():
        return RecommendResponse(answer="Te rog să trimiți o întrebare/preferință validă.")

    answer = run_chat(payload.query)
    audio_url = None
    image_url = None

    if payload.tts:
        from datetime import datetime
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        voice = os.getenv("TTS_VOICE", "alloy")
        model = os.getenv("TTS_MODEL", "gpt-4o-mini-tts")
        out_path = AUDIO_DIR / f"recomandare_{ts}.mp3"
        mp3_path = text_to_speech_openai(answer, out_path=str(out_path), voice=voice, model=model)
        audio_rel = Path(mp3_path).relative_to(STATIC_DIR).as_posix()
        audio_url = f"/static/{audio_rel}"

    if payload.image and generate_image_for_recommendation is not None:
        from datetime import datetime
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        img_model = os.getenv("IMG_MODEL", "gpt-image-1")
        img_size = os.getenv("IMG_SIZE", "1024x1024")
        out_path = IMG_DIR / f"recomandare_{ts}.png"
        img_path = generate_image_for_recommendation(answer, out_path=str(out_path), model=img_model, size=img_size)
        img_rel = Path(img_path).relative_to(STATIC_DIR).as_posix()
        image_url = f"/static/{img_rel}"

    return RecommendResponse(answer=answer, audio_url=audio_url, image_url=image_url)

@app.get("/health")
def health():
    return {"status": "ok"}
