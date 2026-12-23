import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Annotated

import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from task2.arxiv_service import fetch_arxiv_feed, parse_arxiv_entries
from task2.model import ArxivPaper
from task3.arxiv_client import fetch_arxiv_paper

FRONTEND_DIR = Path(__file__).parent / "frontend"

app = FastAPI(title="Поиск статей arXiv - HTML/CSS/JavaScript")

# Allow a separately served frontend to call this API from another local port.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
def search_page() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/article", include_in_schema=False)
def article_page() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "article.html")


@app.get("/api/arxiv/search", response_model=list[ArxivPaper], tags=["Task 4"])
def search_articles(
    query: Annotated[str, Query(min_length=1, max_length=200)],
) -> list[ArxivPaper]:
    normalized_query = query.strip()
    if not normalized_query:
        raise HTTPException(status_code=400, detail="Введите слова для поиска.")

    try:
        xml_bytes = fetch_arxiv_feed(
            normalized_query,
            field="ti",
            max_results=10,
        )
        return parse_arxiv_entries(xml_bytes)
    except requests.Timeout as exc:
        raise HTTPException(
            status_code=504,
            detail="Сервис arXiv не ответил вовремя. Попробуйте позже.",
        ) from exc
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail="Не удалось получить данные от arXiv. Попробуйте позже.",
        ) from exc
    except ET.ParseError as exc:
        raise HTTPException(
            status_code=502,
            detail="Сервис arXiv вернул некорректный ответ.",
        ) from exc


@app.get(
    "/api/arxiv/article",
    response_model=ArxivPaper,
    tags=["Task 4"],
)
def get_article(
    article_id: Annotated[str, Query(alias="id", min_length=1, max_length=300)],
) -> ArxivPaper:
    try:
        paper = fetch_arxiv_paper(article_id)
        if paper is None:
            raise HTTPException(
                status_code=404,
                detail="Статья не найдена. Проверьте ссылку или идентификатор.",
            )
        return paper
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail="Некорректная ссылка или идентификатор статьи arXiv.",
        ) from exc
    except requests.Timeout as exc:
        raise HTTPException(
            status_code=504,
            detail="Сервис arXiv не ответил вовремя. Попробуйте позже.",
        ) from exc
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail="Не удалось получить данные от arXiv. Попробуйте позже.",
        ) from exc
    except ET.ParseError as exc:
        raise HTTPException(
            status_code=502,
            detail="Сервис arXiv вернул некорректный ответ.",
        ) from exc


app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR / "static"),
    name="static",
)
