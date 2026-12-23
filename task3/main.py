import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Annotated

import requests
from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from task2.arxiv_service import fetch_arxiv_feed, parse_arxiv_entries
from .arxiv_client import fetch_arxiv_paper

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
app = FastAPI(title="Поиск статей arXiv - Jinja2")


@app.get("/", response_class=HTMLResponse)
def search_page(
    request: Request,
    query: Annotated[str | None, Query(max_length=200)] = None,
):
    papers = None
    error = None
    normalized_query = query.strip() if query else ""

    if query is not None:
        if not normalized_query:
            papers = []
            error = "Введите слова для поиска."
        else:
            try:
                xml_bytes = fetch_arxiv_feed(
                    normalized_query,
                    field="ti",
                    max_results=10,
                )
                papers = parse_arxiv_entries(xml_bytes)
            except requests.Timeout:
                papers = []
                error = "Сервис arXiv не ответил вовремя. Попробуйте позже."
            except requests.RequestException:
                papers = []
                error = "Не удалось получить данные от arXiv. Попробуйте позже."
            except ET.ParseError:
                papers = []
                error = "Сервис arXiv вернул некорректный ответ."

    return TEMPLATES.TemplateResponse(
        request=request,
        name="arxiv.html",
        context={
            "query": normalized_query,
            "papers": papers,
            "error": error,
        },
    )


@app.get("/article", response_class=HTMLResponse)
def article_page(
    request: Request,
    article_id: Annotated[str, Query(alias="id", min_length=1, max_length=300)],
):
    paper = None
    error = None
    status_code = 200

    try:
        paper = fetch_arxiv_paper(article_id)
        if paper is None:
            error = "Статья не найдена. Проверьте ссылку или идентификатор."
            status_code = 404
    except ValueError:
        error = "Некорректная ссылка или идентификатор статьи arXiv."
        status_code = 400
    except requests.Timeout:
        error = "Сервис arXiv не ответил вовремя. Попробуйте позже."
        status_code = 504
    except requests.RequestException:
        error = "Не удалось получить данные от arXiv. Попробуйте позже."
        status_code = 502
    except ET.ParseError:
        error = "Сервис arXiv вернул некорректный ответ."
        status_code = 502

    return TEMPLATES.TemplateResponse(
        request=request,
        name="article.html",
        context={"paper": paper, "error": error},
        status_code=status_code,
    )
