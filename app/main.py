from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import moderate

app = FastAPI(
    title="Content Moderation API",
    description="AI-powered text moderation: hate speech, violence, sexual content, harassment, self-harm, and spam detection.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(moderate.router)
