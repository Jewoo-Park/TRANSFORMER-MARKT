# ⚽ Transformer Markt

> 축구 이적시장 뉴스를 검색하고, LLM으로 핵심 이슈를 구조화해 요약하는 웹 서비스

**Transformer Markt**는 사용자가 축구선수 이름 또는 구단명을 입력하면, 관련 이적시장 뉴스를 검색하고 LLM을 통해 보기 쉬운 형태로 정리해주는 웹 애플리케이션입니다.

단순 뉴스 검색이 아니라, 여러 기사에 흩어져 있는 이적설 정보를 모아 **이적 이슈 요약, 연결 구단, 이적료, 공신력, 기대효과, 참고 출처** 등을 구조화된 형태로 제공합니다.

---

## 📌 프로젝트 개요

축구 이적시장은 루머, 단독 보도, 공식 발표, 기자 발언, 구단 입장 등이 뒤섞여 있어 정보를 빠르게 파악하기 어렵습니다.

Transformer Markt는 이러한 문제를 해결하기 위해 다음과 같은 흐름으로 동작합니다.

```text
사용자 입력
↓
관련 이적 뉴스 검색
↓
검색 결과 필터링
↓
LLM 기반 구조화 요약
↓
프론트엔드 카드 UI로 표시
```

예를 들어 사용자가 `Julian Alvarez`를 검색하면, 서비스는 관련 이적 뉴스를 검색한 뒤 다음과 같은 정보를 요약합니다.

```text
- 현재 이적 이슈
- 현재 소속팀
- 연결 구단
- 보도된 이적료
- 이적 가능성
- 공신력 판단
- 기대효과
- 참고 기사
```

---

## ✨ 주요 기능

### 🔎 선수 / 구단 검색

사용자는 축구선수 이름이나 구단명을 입력할 수 있습니다.

예시:

```text
Julian Alvarez
Manchester United
Son Heung-min
Kim Min-jae
```

---

### 📰 실시간 이적 뉴스 검색

백엔드는 Tavily API를 사용해 검색어와 관련된 최신 축구 이적시장 뉴스를 가져옵니다.

검색어는 단순히 입력값만 사용하는 것이 아니라, 이적시장 관련 키워드를 함께 조합해 더 적절한 결과를 찾도록 구성했습니다.

예시:

```text
"Julian Alvarez" football transfer news rumor linked club target signing contract fee
```

검색 결과는 다음 기준으로 필터링됩니다.

```text
- 검색한 선수 또는 구단을 직접 언급하는가
- 이적시장 관련 키워드가 포함되어 있는가
- 축구 관련 매체 또는 스포츠 도메인인가
- 루머, 제안, 계약, 이적료, 관심 구단 등의 정보가 있는가
```

---

### 🤖 LLM 기반 이적 이슈 요약

검색된 기사들은 OpenAI API를 통해 구조화된 요약으로 변환됩니다.

LLM은 제공된 기사 내용만을 바탕으로 요약하며, 기사에 없는 정보는 임의로 생성하지 않도록 설계했습니다.

요약 결과에는 다음 항목이 포함됩니다.

```text
- 선수명
- 현재 소속팀
- 연결 구단
- 이적 가능성
- 예상 이적료
- 핵심 요약
- 공신력
- 공신력 판단 이유
- 기대효과
- 참고 기사
```

---

### 📊 공신력 판단

이적설은 출처에 따라 신뢰도가 크게 다르기 때문에, Transformer Markt는 각 이슈에 대해 공신력 수준을 함께 제공합니다.

공신력은 다음 기준을 바탕으로 판단됩니다.

```text
High
- 구단 공식 발표
- 여러 주요 매체의 구체적 보도
- 실제 제안, 이적료, 계약 조건 등 명확한 정보 존재

Medium
- 신뢰 가능한 매체의 보도
- 공식 발표는 아니지만 구체적 정황 존재

Low
- 출처가 약한 루머
- 단순 관심 또는 모니터링 수준
- 구체적 근거 부족
```

---

### 🔗 출처 기반 요약

LLM 요약 결과에는 사용된 기사 출처가 함께 제공됩니다.

각 출처는 다음 정보를 포함합니다.

```text
- 기사 제목
- 언론사
- URL
- 발행일
```

이를 통해 사용자는 요약 결과만 보는 것이 아니라, 실제 근거 기사도 함께 확인할 수 있습니다.

---

## 🧱 기술 스택

### Frontend

| 기술 | 역할 |
|---|---|
| Next.js | 웹 프론트엔드 프레임워크 |
| TypeScript | 타입 안정성 확보 |
| CSS | 기본 UI 스타일링 |

### Backend

| 기술 | 역할 |
|---|---|
| FastAPI | 백엔드 API 서버 |
| Python | 검색, API 처리, LLM 연동 |
| Pydantic | 요청/응답 데이터 검증 |
| Uvicorn | FastAPI 서버 실행 |

### External APIs

| 서비스 | 역할 |
|---|---|
| Tavily API | 이적 뉴스 검색 |
| OpenAI API | 기사 기반 구조화 요약 생성 |

---

## 🗂️ 프로젝트 구조

```text
TRANSFORMER MARKT/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── README.md
│   └── .env
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx
│   │   ├── layout.tsx
│   │   └── globals.css
│   ├── package.json
│   ├── package-lock.json
│   ├── tsconfig.json
│   └── README.md
│
└── README.md
```

---

## 🔄 서비스 동작 흐름

```text
1. 사용자가 프론트엔드에서 선수명 또는 구단명을 입력한다.

2. 프론트엔드는 백엔드의 /transfer-summary API를 호출한다.

3. 백엔드는 입력값을 바탕으로 Tavily API를 사용해 관련 이적 뉴스를 검색한다.

4. 검색 결과 중 축구 이적시장 관련성이 높은 기사만 필터링한다.

5. 필터링된 기사 제목, URL, 날짜, 요약문을 OpenAI API에 전달한다.

6. OpenAI 모델은 기사 내용을 바탕으로 구조화된 이적 요약 JSON을 생성한다.

7. 백엔드는 요약 결과와 출처 목록을 프론트엔드에 반환한다.

8. 프론트엔드는 결과를 카드 형태로 사용자에게 보여준다.
```

---

## 📡 주요 API

### `GET /health`

백엔드 서버 상태 확인용 API입니다.

#### Response

```json
{
  "status": "ok"
}
```

---

### `POST /search-news`

입력한 선수명 또는 구단명을 바탕으로 관련 이적 뉴스를 검색합니다.

#### Request

```json
{
  "query": "Julian Alvarez"
}
```

#### Response

```json
{
  "query": "Julian Alvarez",
  "search_query": "\"Julian Alvarez\" football transfer news rumor linked club target signing contract fee",
  "articles": [
    {
      "title": "Julian Alvarez: Real Madrid announce £129m bid...",
      "url": "https://...",
      "publisher": "Sky Sports",
      "published_at": "Tue, 09 Jun 2026 17:48:17 GMT",
      "snippet": "Real Madrid announced they have had a €150m bid..."
    }
  ]
}
```

---

### `POST /transfer-summary`

검색된 기사들을 기반으로 LLM이 구조화된 이적 요약을 생성합니다.

#### Request

```json
{
  "query": "Julian Alvarez"
}
```

#### Response

```json
{
  "query": "Julian Alvarez",
  "player_name": "Julian Alvarez",
  "current_club": "Atletico Madrid",
  "linked_clubs": ["Real Madrid", "Barcelona"],
  "transfer_possibility": "Medium",
  "estimated_fee": {
    "eur": "150 million",
    "gbp": "129 million",
    "krw": "Not reported"
  },
  "summary": "Real Madrid made an official €150m bid for Julian Alvarez which Atletico Madrid rejected...",
  "reliability": {
    "level": "High",
    "reason": "Official statements from Real Madrid and Atletico Madrid confirm the bid and rejection."
  },
  "expected_impact": "A transfer of Alvarez to either Real Madrid or Barcelona would be significant...",
  "sources": [
    {
      "title": "Julian Alvarez: Real Madrid announce £129m bid...",
      "publisher": "Sky Sports",
      "url": "https://...",
      "published_at": "Tue, 09 Jun 2026 17:48:17 GMT"
    }
  ]
}
```

---

## ⚙️ 실행 방법

### 1. Backend 실행

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

백엔드는 기본적으로 다음 주소에서 실행됩니다.

```text
http://127.0.0.1:8000
```

---

### 2. Frontend 실행

```bash
cd frontend
npm install
npm run dev
```

프론트엔드는 기본적으로 다음 주소에서 실행됩니다.

```text
http://localhost:3000
```

---

## 🔐 환경 변수

백엔드에서 외부 API를 사용하기 위해 `.env` 파일이 필요합니다.

`backend/.env` 파일을 생성한 뒤 아래 값을 추가합니다.

```env
TAVILY_API_KEY=your_tavily_api_key
OPENAI_API_KEY=your_openai_api_key
```

주의:

```text
.env 파일은 절대 GitHub에 업로드하면 안 됩니다.
API 키는 외부에 노출되지 않도록 관리해야 합니다.
```

---

## ✅ 현재 구현 상태

현재 구현된 기능은 다음과 같습니다.

```text
- FastAPI 백엔드 서버
- Next.js 프론트엔드
- 프론트엔드 ↔ 백엔드 API 연결
- Tavily 기반 실시간 뉴스 검색
- 검색 결과 관련성 필터링
- OpenAI 기반 구조화 요약 생성
- 출처 기사 목록 반환
- 공신력 판단
```

---

## 🚧 향후 개선 방향

현재 버전은 MVP 단계이며, 이후 다음 기능들을 추가할 수 있습니다.

```text
- 원화 환율 변환 기능
- 언론사명 자동 추출 개선
- 검색 결과 캐싱
- 데이터베이스 저장
- 인기 검색어 기능
- 선수 프로필 보강
- 공신력 점수화 로직 개선
- 프론트엔드 UI 고도화
- 배포
```

---

## 🎯 프로젝트 의의

Transformer Markt는 단순한 뉴스 검색 서비스가 아니라, **실시간 검색과 LLM 요약을 결합한 RAG-style 웹 애플리케이션**입니다.

이 프로젝트를 통해 다음 역량을 실습하고자 했습니다.

```text
- LLM API 활용
- 검색 기반 정보 수집
- 구조화된 JSON 응답 설계
- FastAPI 백엔드 개발
- Next.js 프론트엔드 개발
- 프론트엔드와 백엔드 연동
- 외부 API 연동
- 출처 기반 요약 설계
```

---

## 📄 License

This project is for learning and portfolio purposes.
