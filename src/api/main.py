
from fastapi import FastAPI
from src.api.routes import knowledge

app = FastAPI(
    title="KnowledgeHub API",
    description="Motor insurance knowledge assistant",
    version="1.0.0"
)

app.include_router(knowledge.router)


@app.get("/")
def home():
    return {"message": "KnowledgeHub API is running"}
