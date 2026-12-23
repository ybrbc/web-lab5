const API_BASE_URL = "http://127.0.0.1:8085";

const message = document.querySelector("#message");
const article = document.querySelector("#article");
const articleId = new URLSearchParams(window.location.search).get("id");

loadArticle();

async function loadArticle() {
    if (!articleId) {
        showError("Не указан идентификатор статьи.");
        return;
    }

    try {
        const url = new URL(`${API_BASE_URL}/api/arxiv/article`);
        url.searchParams.set("id", articleId);

        const response = await fetch(url);
        const paper = await response.json();
        if (!response.ok) {
            throw new Error(paper.detail || "Не удалось загрузить статью.");
        }

        document.querySelector("#article-title").textContent = paper.title;
        document.querySelector("#article-authors").textContent =
            paper.authors.join(", ") || "Не указаны";
        document.querySelector("#article-date").textContent = paper.published;

        const link = document.querySelector("#article-link");
        link.href = paper.link;
        link.textContent = paper.link;

        document.querySelector("#article-summary").textContent = paper.summary;
        article.hidden = false;
        message.textContent = "";
    } catch (error) {
        showError(error.message || "Не удалось подключиться к серверу.");
    }
}

function showError(text) {
    message.textContent = text;
    message.classList.add("error");
}
