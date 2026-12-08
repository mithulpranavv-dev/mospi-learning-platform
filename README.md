**AI Learning Platform for MoSPI**

Smart India Hackathon 2026 (internal round) · Team TRIBYTES

A learning platform for India's Official Statistical System. It finds competency gaps for a chosen role, recommends courses by meaning using embeddings, and generates quizzes from uploaded study material using an LLM.

Note: this repository is a clean rebuild of the project made after the original files were lost. The course list and role targets in `backend/data` are sample data.

**Stack**

- Frontend: React (Vite)
- Backend: FastAPI
- LLM: Groq API (quiz generation)
- Embeddings: sentence-transformers (falls back to a built-in bag-of-words matcher if the model cannot be loaded)

**How it works**

1. You pick a role and rate yourself from 0 to 5 on each competency.
2. The backend compares your scores with the role targets and ranks the gaps.
3. Each gap is turned into a text query and matched against course descriptions with embedding similarity.
4. Upload a PDF or text file, or paste text, and the LLM writes multiple choice questions. Without an API key an offline fill-in-the-blank generator is used instead.

**Run the backend**

```
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

Put your Groq key in `.env` as `GROQ_API_KEY`. The first run downloads the embedding model.

**Run the frontend**

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The dev server proxies `/api` to port 8000.

**API**

- `GET /api/health`
- `GET /api/catalog`
- `POST /api/assess` with `{ "role": "stat_officer", "scores": { "sampling": 2 } }`
- `POST /api/quiz` as multipart form with `file` or `text`, and `count`
