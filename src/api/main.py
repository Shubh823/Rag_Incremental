
from fastapi import FastAPI
from src.api.routes import knowledge
from src.api.routes.claims import router as claims_router
from src.api.routes.assistant import router as assistant_router
from src.api.routes.chats import router as chats_router

from dotenv import load_dotenv
load_dotenv()

app = FastAPI(
    title="KnowledgeHub API",
    description="Motor insurance knowledge assistant",
    version="1.0.0"
)

app.include_router(knowledge.router)
app.include_router(claims_router)
app.include_router(assistant_router)
app.include_router(chats_router)


@app.get("/")
def home():
    return {"message": "KnowledgeHub API is running"}
