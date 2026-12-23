const API_BASE_URL = "http://127.0.0.1:8085";

const searchForm = document.querySelector("#search-form");
const queryInput = document.querySelector("#query");
const searchButton = document.querySelector("#search-button");
const message = document.querySelector("#message");
const resultsSection = document.querySelector("#results-section");
const resultsList = document.querySelector("#results-list");
const resultsCount = document.querySelector("#results-count");

searchForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const query = queryInput.value.trim();
    if (!query) {
        showMessage("Введите слова для поиска.", true);
        return;
    }

    searchButton.disabled = true;
    resultsSection.hidden = true;
    resultsList.replaceChildren();
    showMessage("Выполняется поиск...");

    try {
        const url = new URL(`${API_BASE_URL}/api/arxiv/search`);
        url.searchParams.set("query", query);

        const response = await fetch(url);
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || "Не удалось выполнить поиск.");
        }

        renderPapers(data);
    } catch (error) {
        showMessage(error.message || "Не удалось подключиться к серверу.", true);
    } finally {
        searchButton.disabled = false;
    }
});

function renderPapers(papers) {
    resultsList.replaceChildren();
    resultsCount.textContent = `Найдено: ${papers.length}`;
    resultsSection.hidden = false;

    if (papers.length === 0) {
        showMessage("По вашему запросу ничего не найдено.");
        return;
    }

    for (const paper of papers) {
        const item = document.createElement("li");
        item.className = "paper-card";

        const title = document.createElement("a");
        title.className = "paper-title";
        title.href = `${API_BASE_URL}/article?id=${encodeURIComponent(paper.link)}`;
        title.textContent = paper.title;

        const meta = document.createElement("div");
        meta.className = "paper-meta";

        const authors = document.createElement("p");
        authors.textContent = `Авторы: ${paper.authors.join(", ") || "не указаны"}`;

        const date = document.createElement("p");
        date.textContent = `Дата публикации: ${paper.published}`;

        const externalLink = document.createElement("a");
        externalLink.href = paper.link;
        externalLink.target = "_blank";
        externalLink.rel = "noopener noreferrer";
        externalLink.textContent = "Открыть на arXiv";

        meta.append(authors, date, externalLink);
        item.append(title, meta);
        resultsList.append(item);
    }

    showMessage("");
}

function showMessage(text, isError = false) {
    message.textContent = text;
    message.classList.toggle("error", isError);
}
