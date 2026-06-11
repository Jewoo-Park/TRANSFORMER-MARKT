# Transformer Markt Backend

This backend currently includes:

- `GET /health`
- `POST /transfer-summary` with Tavily article search and OpenAI summarization
- `POST /search-news` for Tavily-powered football transfer news search

This backend does not use RAG, a database, authentication, or deployment configuration yet.

## Create a Python virtual environment

From the `backend` folder:

```bash
python3 -m venv .venv
```

## Activate the virtual environment

On macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

## Install dependencies

```bash
pip install -r requirements.txt
```

## Create backend/.env

Create a file named `.env` inside the `backend` folder:

```text
backend/.env
```

Add your Tavily API key:

```env
TAVILY_API_KEY=your_tavily_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

Do not hard-code API keys in `main.py`.

## Run the FastAPI server locally

```bash
uvicorn main:app --reload
```

The API will run at:

```text
http://127.0.0.1:8000
```

## Test GET /health

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

## Test POST /transfer-summary

```bash
curl -X POST http://127.0.0.1:8000/transfer-summary \
  -H "Content-Type: application/json" \
  -d '{"query": "Julian Alvarez"}'
```

This searches transfer news with Tavily, sends the relevant article data to OpenAI, and returns a structured transfer summary.

Expected response shape:

```json
{
  "query": "Julian Alvarez",
  "player_name": "Julian Alvarez",
  "current_club": "Example Club",
  "linked_clubs": ["Example Linked Club"],
  "transfer_possibility": "Medium",
  "estimated_fee": {
    "eur": "Not reported",
    "gbp": "Not reported",
    "krw": "Not reported"
  },
  "summary": "Short summary based only on the source articles.",
  "reliability": {
    "level": "Medium",
    "reason": "Brief reason based on source quality and specificity."
  },
  "expected_impact": "Short tactical or commercial impact.",
  "sources": [
    {
      "title": "Source article title",
      "publisher": "Source publisher",
      "url": "https://example.com/article",
      "published_at": "2026-06-12"
    }
  ]
}
```

If no relevant transfer articles are found, the endpoint still returns a valid response explaining that there was not enough evidence.

## Test POST /search-news

Make sure `backend/.env` contains `TAVILY_API_KEY`, then restart the backend server.

```bash
curl -X POST http://127.0.0.1:8000/search-news \
  -H "Content-Type: application/json" \
  -d '{"query": "Kim Min-jae"}'
```

More examples:

```bash
curl -X POST http://127.0.0.1:8000/search-news \
  -H "Content-Type: application/json" \
  -d '{"query": "Son Heung-min"}'
```

```bash
curl -X POST http://127.0.0.1:8000/search-news \
  -H "Content-Type: application/json" \
  -d '{"query": "Manchester United"}'
```

Expected response shape:

```json
{
  "query": "Kim Min-jae",
  "search_query": "\"Kim Min-jae\" football transfer news rumor linked club target signing contract fee",
  "articles": [
    {
      "title": "Example article title",
      "url": "https://example.com/article",
      "publisher": "Unknown",
      "published_at": "Unknown",
      "snippet": "Short article snippet..."
    }
  ]
}
```

If Tavily does not find articles, `articles` will be an empty list.

## Search quality filtering

`POST /search-news` asks Tavily for more results than it returns. It requests up to 15 search results, scores them for football transfer relevance, filters noisy results, and returns the top 5 matching articles.

The search query now wraps the user query in quotation marks. For example, `Kim Min-jae` becomes:

```text
"Kim Min-jae" football transfer news rumor linked club target signing contract fee
```

This helps prioritize articles that directly mention the searched player or club.

The simple scoring logic gives priority to articles that:

- mention the exact original query in the title, snippet, or URL
- mention meaningful parts of the query, such as `kim`, `min`, and `jae`
- contain transfer-related words like `transfer`, `signing`, `fee`, `contract`, `loan`, `linked`, or `deal`
- appear to come from sports or football sources

The filtering also uses a player/team relevance gate. Broad football transfer articles are filtered out if they do not mention the queried player or club, or enough meaningful parts of the query.

This should reduce obviously unrelated results such as political news, general country news, entertainment articles, broad non-transfer stories, and generic transfer roundups that do not mention the searched player or club.

## OpenAI summarization

`POST /transfer-summary` uses the same filtered Tavily articles as context for OpenAI. The prompt instructs the model to:

- summarize only from the provided article data
- avoid inventing facts
- use `Unknown` or `Not reported` when information is missing
- avoid claiming a transfer is confirmed unless the sources clearly say it is official
- avoid currency conversion in this milestone

The endpoint keeps the same response shape used by the frontend.
