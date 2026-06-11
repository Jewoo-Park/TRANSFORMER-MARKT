# Transformer Markt Frontend

This is Milestone 1 of Transformer Markt: a minimal Next.js frontend that calls the dummy FastAPI backend.

The backend must be running at:

```text
http://127.0.0.1:8000
```

## Install dependencies

From the `frontend` folder:

```bash
npm install
```

## Run the frontend development server

```bash
npm run dev
```

The frontend will usually run at:

```text
http://localhost:3000
```

## Test the full local flow

1. Start the backend in one terminal:

```bash
cd backend
source .venv/bin/activate
uvicorn main:app --reload
```

2. Start the frontend in another terminal:

```bash
cd frontend
npm run dev
```

3. Open `http://localhost:3000` in your browser.
4. Type `Kim Min-jae`.
5. Click `Search`.
6. The dummy transfer summary from the FastAPI backend should appear on the page.
