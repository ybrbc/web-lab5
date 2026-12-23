from fastapi import FastAPI
from .arxiv_service import arxiv_router

app = FastAPI(title="Поиск статей arXiv - API")
app.include_router(arxiv_router)
