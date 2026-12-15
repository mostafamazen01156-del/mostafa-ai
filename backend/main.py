import os
from pathlib import Path
from typing import List, Literal
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
API_KEY = os.getenv("AI_API_KEY", "").strip()
BASE_URL = os.getenv("AI_BASE_URL", "").rstrip("/")
MODEL = os.getenv("AI_MODEL", "").strip()
SYSTEM_PROMPT = os.getenv("AI_SYSTEM_PROMPT", "").strip()

app = FastAPI(title="MOSTAFA AI API", version="1.0.0")
app.mount("/static", StaticFiles(directory=FRONTEND), name="static")
app.mount("/assets", StaticFiles(directory=FRONTEND / "assets"), name="assets")

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=50000)

class ChatRequest(BaseModel):
    messages: List[Message] = Field(min_length=1, max_length=60)

@app.get("/")
async def index():
    return FileResponse(FRONTEND / "index.html")

@app.get("/style.css")
async def css():
    return FileResponse(FRONTEND / "style.css", media_type="text/css")

@app.get("/app.js")
async def js():
    return FileResponse(FRONTEND / "app.js", media_type="application/javascript")

@app.get("/fonts.css")
async def fonts():
    return FileResponse(FRONTEND / "fonts.css", media_type="text/css")

@app.get("/api/health")
async def health():
    return {"ok": True, "configured": bool(API_KEY and BASE_URL and MODEL), "model": MODEL or "غير محدد"}

@app.post("/api/chat")
async def chat(body: ChatRequest):
    if not (API_KEY and BASE_URL and MODEL):
        raise HTTPException(503, "خدمة الرد غير مهيأة على الخادم.")
    messages = ([{"role": "system", "content": SYSTEM_PROMPT}] if SYSTEM_PROMPT else [])
    messages.extend({"role": m.role, "content": m.content} for m in body.messages)
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0)) as client:
            response = await client.post(f"{BASE_URL}/chat/completions", json={"model": MODEL, "messages": messages, "temperature": 0.7}, headers=headers)
        if response.status_code >= 400:
            raise HTTPException(response.status_code, "مزود الخدمة رفض الطلب.")
        data = response.json()
        reply = data["choices"][0]["message"]["content"]
        if isinstance(reply, list):
            reply = "".join(part.get("text", "") for part in reply if isinstance(part, dict))
        return {"ok": True, "text": str(reply), "model": "MOSTAFA AI"}
    except HTTPException:
        raise
    except httpx.TimeoutException:
        raise HTTPException(504, "انتهت مهلة الاتصال بالخدمة.")
    except Exception:
        raise HTTPException(502, "تعذر الاتصال بالخدمة.")
