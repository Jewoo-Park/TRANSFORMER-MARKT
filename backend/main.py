import json
import os
from pathlib import Path
import re
from typing import Any, List

from openai import OpenAI, OpenAIError
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


load_dotenv(Path(__file__).with_name(".env"))

app = FastAPI(title="Transformer Markt Backend")

TRANSFER_KEYWORDS = [
    "transfer",
    "football",
    "club",
    "signing",
    "signed",
    "joins",
    "joined",
    "bid",
    "fee",
    "contract",
    "loan",
    "target",
    "linked",
    "rumor",
    "rumour",
    "move",
    "deal",
    "bayern",
    "munich",
    "manchester",
    "united",
    "inter",
    "tottenham",
    "premier league",
    "bundesliga",
    "serie a",
    "la liga",
    "psg",
    "real madrid",
    "barcelona",
]

SPORTS_SOURCE_KEYWORDS = [
    "espn",
    "sky sports",
    "skysports",
    "bbc sport",
    "football",
    "goal",
    "transfermarkt",
    "the athletic",
    "athletic",
    "sports",
    "sport",
    "soccer",
    "marca",
    "as.com",
    "fabrizio",
]

# Allow a future local Next.js frontend to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TransferSummaryRequest(BaseModel):
    query: str


class EstimatedFee(BaseModel):
    eur: str
    gbp: str
    krw: str


class Reliability(BaseModel):
    level: str
    reason: str


class SourceArticle(BaseModel):
    title: str
    publisher: str
    url: str
    published_at: str


class TransferSummaryResponse(BaseModel):
    query: str
    player_name: str
    current_club: str
    linked_clubs: List[str]
    transfer_possibility: str
    estimated_fee: EstimatedFee
    summary: str
    reliability: Reliability
    expected_impact: str
    sources: List[SourceArticle]


class TransferSummaryLLMOutput(BaseModel):
    player_name: str
    current_club: str
    linked_clubs: List[str]
    transfer_possibility: str
    estimated_fee: EstimatedFee
    summary: str
    reliability: Reliability
    expected_impact: str


class NewsSearchRequest(BaseModel):
    query: str


class NewsArticle(BaseModel):
    title: str
    url: str
    publisher: str
    published_at: str
    snippet: str


class NewsSearchResponse(BaseModel):
    query: str
    search_query: str
    articles: List[NewsArticle]


def build_transfer_search_query(query: str) -> str:
    return (
        f'"{query}" football transfer news rumor linked club target '
        "signing contract fee"
    )


def get_meaningful_query_parts(query: str) -> List[str]:
    ignored_words = {"fc", "cf", "sc", "the", "and"}
    tokens = re.findall(r"[a-z0-9]+", query.lower())

    if len(tokens) == 1 and tokens[0] in {"united", "city"}:
        return []

    return [
        part
        for part in tokens
        if len(part) >= 3 and part not in ignored_words
    ]


def normalize_text_for_matching(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def get_normalized_words(text: str) -> set[str]:
    return set(normalize_text_for_matching(text).split())


def contains_exact_query(text: str, original_query: str) -> bool:
    normalized_text = normalize_text_for_matching(text)
    normalized_query = normalize_text_for_matching(original_query)
    return normalized_query in normalized_text


def get_matched_keywords(text: str) -> List[str]:
    lowered_text = text.lower()
    return [keyword for keyword in TRANSFER_KEYWORDS if keyword in lowered_text]


def looks_like_sports_source(title: str, url: str) -> bool:
    source_text = f"{title} {url}".lower()
    return any(keyword in source_text for keyword in SPORTS_SOURCE_KEYWORDS)


def count_query_tokens_in_text(text: str, original_query: str) -> int:
    normalized_words = get_normalized_words(text)
    return sum(
        1
        for query_part in get_meaningful_query_parts(original_query)
        if query_part in normalized_words
    )


def has_player_or_team_relevance(
    result: dict[str, Any],
    original_query: str,
    transfer_keyword_count: int,
) -> bool:
    title = result.get("title") or ""
    snippet = result.get("content") or ""
    combined_text = f"{title} {snippet}"

    if contains_exact_query(combined_text, original_query):
        return True

    token_count = count_query_tokens_in_text(combined_text, original_query)
    if token_count >= 2:
        return True

    return transfer_keyword_count >= 4 and token_count >= 1


def score_tavily_result(result: dict[str, Any], original_query: str) -> int:
    title = result.get("title") or ""
    snippet = result.get("content") or ""
    url = result.get("url") or ""

    combined_text = f"{title} {snippet}".lower()
    title_words = get_normalized_words(title)
    snippet_words = get_normalized_words(snippet)

    score = 0

    if contains_exact_query(title, original_query):
        score += 8
    if contains_exact_query(snippet, original_query):
        score += 5
    if contains_exact_query(url, original_query):
        score += 2

    for query_part in get_meaningful_query_parts(original_query):
        if query_part in title_words:
            score += 2
        if query_part in snippet_words:
            score += 1

    matched_keywords = get_matched_keywords(combined_text)
    score += len(matched_keywords)

    if looks_like_sports_source(title, url):
        score += 1

    return score


def normalize_tavily_result(result: dict[str, Any]) -> NewsArticle:
    return NewsArticle(
        title=result.get("title") or "Untitled",
        url=result.get("url") or "",
        publisher=result.get("publisher") or "Unknown",
        published_at=(
            result.get("published_at")
            or result.get("published_date")
            or "Unknown"
        ),
        snippet=result.get("content") or "",
    )


def search_transfer_news(query: str) -> NewsSearchResponse:
    tavily_api_key = os.getenv("TAVILY_API_KEY")
    if not tavily_api_key:
        raise HTTPException(
            status_code=500,
            detail="TAVILY_API_KEY is missing. Add it to backend/.env.",
        )

    search_query = build_transfer_search_query(query)

    try:
        response = requests.post(
            "https://api.tavily.com/search",
            headers={
                "Authorization": f"Bearer {tavily_api_key}",
                "Content-Type": "application/json",
            },
            json={
                "query": search_query,
                "topic": "news",
                "search_depth": "advanced",
                "max_results": 15,
                "include_answer": False,
                "include_raw_content": False,
            },
            timeout=20,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"Tavily API request failed: {error}",
        ) from error

    data = response.json()
    results = data.get("results", [])

    scored_results = []
    for result in results:
        title = result.get("title") or ""
        snippet = result.get("content") or ""
        combined_text = f"{title} {snippet}"
        matched_keywords = get_matched_keywords(combined_text)
        relevance_score = score_tavily_result(result, query)
        has_query_relevance = has_player_or_team_relevance(
            result,
            query,
            len(matched_keywords),
        )

        if relevance_score > 0 and matched_keywords and has_query_relevance:
            scored_results.append(
                {
                    "result": result,
                    "score": relevance_score,
                }
            )

    scored_results.sort(key=lambda item: item["score"], reverse=True)

    articles = [
        normalize_tavily_result(item["result"])
        for item in scored_results[:5]
    ]

    return NewsSearchResponse(
        query=query,
        search_query=search_query,
        articles=articles,
    )


def build_no_evidence_response(query: str) -> TransferSummaryResponse:
    return TransferSummaryResponse(
        query=query,
        player_name=query,
        current_club="Unknown",
        linked_clubs=[],
        transfer_possibility="Unknown",
        estimated_fee=EstimatedFee(
            eur="Not reported",
            gbp="Not reported",
            krw="Not reported",
        ),
        summary=(
            "Not enough relevant transfer news evidence was found for this "
            "query."
        ),
        reliability=Reliability(
            level="Low",
            reason="No sufficiently relevant source articles were found.",
        ),
        expected_impact="Not reported",
        sources=[],
    )


def build_sources_from_articles(
    articles: List[NewsArticle],
) -> List[SourceArticle]:
    return [
        SourceArticle(
            title=article.title,
            publisher=article.publisher,
            url=article.url,
            published_at=article.published_at,
        )
        for article in articles
    ]


def summarize_transfer_with_openai(
    query: str,
    articles: List[NewsArticle],
) -> TransferSummaryLLMOutput:
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY is missing. Add it to backend/.env.",
        )

    client = OpenAI(api_key=openai_api_key)
    article_context = [
        article.model_dump()
        for article in articles
    ]

    system_prompt = (
        "You are a football transfer market analyst. Summarize only from "
        "the provided article data. Do not invent facts. If information is "
        "not available, use 'Unknown' or 'Not reported'. Do not claim a "
        "transfer is confirmed unless the articles clearly say it is "
        "official. Distinguish official bids, rumors, interest, monitoring, "
        "and completed transfers. Keep the summary short and readable."
    )
    user_prompt = (
        f"User query: {query}\n\n"
        "Article data:\n"
        f"{json.dumps(article_context, ensure_ascii=False, indent=2)}\n\n"
        "Return JSON only. For transfer_possibility use one of: Low, Medium, "
        "High, Unknown. For reliability.level use one of: Low, Medium, High. "
        "Do not perform currency conversion. If only EUR or GBP is reported, "
        "include that amount and set unavailable currencies to 'Not reported'. "
        "Set KRW to 'Not reported' unless directly present in the sources."
    )

    try:
        completion = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "transfer_summary",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": [
                            "player_name",
                            "current_club",
                            "linked_clubs",
                            "transfer_possibility",
                            "estimated_fee",
                            "summary",
                            "reliability",
                            "expected_impact",
                        ],
                        "properties": {
                            "player_name": {"type": "string"},
                            "current_club": {"type": "string"},
                            "linked_clubs": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                            "transfer_possibility": {
                                "type": "string",
                                "enum": ["Low", "Medium", "High", "Unknown"],
                            },
                            "estimated_fee": {
                                "type": "object",
                                "additionalProperties": False,
                                "required": ["eur", "gbp", "krw"],
                                "properties": {
                                    "eur": {"type": "string"},
                                    "gbp": {"type": "string"},
                                    "krw": {"type": "string"},
                                },
                            },
                            "summary": {"type": "string"},
                            "reliability": {
                                "type": "object",
                                "additionalProperties": False,
                                "required": ["level", "reason"],
                                "properties": {
                                    "level": {
                                        "type": "string",
                                        "enum": ["Low", "Medium", "High"],
                                    },
                                    "reason": {"type": "string"},
                                },
                            },
                            "expected_impact": {"type": "string"},
                        },
                    },
                },
            },
        )
    except OpenAIError as error:
        raise HTTPException(
            status_code=502,
            detail=f"OpenAI API request failed: {error}",
        ) from error

    content = completion.choices[0].message.content
    if not content:
        raise HTTPException(
            status_code=502,
            detail="OpenAI returned an empty response.",
        )

    try:
        parsed_content = json.loads(content)
        return TransferSummaryLLMOutput.model_validate(parsed_content)
    except (json.JSONDecodeError, ValueError) as error:
        raise HTTPException(
            status_code=502,
            detail="OpenAI returned invalid transfer summary JSON.",
        ) from error


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/search-news", response_model=NewsSearchResponse)
def search_news(request: NewsSearchRequest) -> NewsSearchResponse:
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    return search_transfer_news(query)


@app.post("/transfer-summary", response_model=TransferSummaryResponse)
def create_transfer_summary(
    request: TransferSummaryRequest,
) -> TransferSummaryResponse:
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    news_response = search_transfer_news(query)
    if not news_response.articles:
        return build_no_evidence_response(query)

    llm_summary = summarize_transfer_with_openai(
        query,
        news_response.articles,
    )

    return TransferSummaryResponse(
        query=query,
        player_name=llm_summary.player_name,
        current_club=llm_summary.current_club,
        linked_clubs=llm_summary.linked_clubs,
        transfer_possibility=llm_summary.transfer_possibility,
        estimated_fee=llm_summary.estimated_fee,
        summary=llm_summary.summary,
        reliability=llm_summary.reliability,
        expected_impact=llm_summary.expected_impact,
        sources=build_sources_from_articles(news_response.articles),
    )
