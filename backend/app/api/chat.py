"""
Chat & Voice Assistant API routes.
"""
from fastapi import APIRouter, Request, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from app.core.security import get_current_user
from app.services.chat_service import get_response, detect_language, get_voice_settings, LANGUAGES

router = APIRouter()


class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: Optional[str] = Field(default="auto", max_length=5)
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    text: str
    language: str
    suggestions: List[str]
    session_id: str
    timestamp: str
    audio_url: Optional[str] = None


class VoiceInput(BaseModel):
    audio_data: str = Field(..., description="Base64 encoded audio")
    language: Optional[str] = Field(default="auto")
    format: Optional[str] = Field(default="webm")


@router.get("/languages")
async def get_supported_languages():
    """Get list of supported languages for chat and voice."""
    return {
        "languages": [
            {"code": code, "name": info["name"], "native": info["native"]}
            for code, info in LANGUAGES.items()
        ],
        "default": "en"
    }


@router.post("/chat", response_model=ChatResponse)
async def chat(
    data: ChatMessage,
    request: Request,
    current_user=Depends(get_current_user),
):
    """
    Chat endpoint - receives text and returns AI response.
    Supports multilingual input and output.
    """
    session_id = data.session_id or f"session_{current_user.id[:8]}"
    
    lang = data.language
    if lang == "auto" or not lang:
        lang = detect_language(data.message)
    
    response = await get_response(data.message, lang)
    
    return ChatResponse(
        text=response["text"],
        language=response["language"],
        suggestions=response.get("suggestions", []),
        session_id=session_id,
        timestamp=datetime.now().isoformat(),
    )


@router.post("/voice/input")
async def voice_to_text(
    data: VoiceInput,
    current_user=Depends(get_current_user),
):
    """
    Convert voice input to text.
    Uses Web Speech API on frontend for browser-based recognition.
    """
    return {
        "text": "Voice input processed on frontend",
        "language": data.language,
        "status": "ok"
    }


@router.get("/voice/output/languages")
async def get_voice_languages():
    """Get supported voice output languages with proper BCP47 codes."""
    return {
        "voices": [
            {"code": code, "name": info["name"], "voice_code": info["voice"]}
            for code, info in LANGUAGES.items()
        ]
    }


@router.post("/voice/output/test")
async def test_voice(
    text: str = "Hello, this is a test of the voice assistant.",
    lang: str = "en"
):
    """Test endpoint for voice synthesis settings."""
    settings = get_voice_settings(lang)
    return {
        "text": text,
        "language": lang,
        "voice_code": settings["voice"],
        "message": "Use browser's SpeechSynthesis API with these settings"
    }
