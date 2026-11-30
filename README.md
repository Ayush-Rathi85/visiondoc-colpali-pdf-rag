# VisionDoc Search — OCR-Free ColPali Visual PDF RAG

An end-to-end visual document retrieval system powered by **ColPali / ColQwen2**, **FAISS**, **FastAPI**, and **Next.js**. Instead of relying on brittle OCR or text-extraction pipelines, VisionDoc Search renders PDF pages directly as images, computes multi-vector late-interaction visual embeddings, and retrieves the exact relevant pages—preserving complex tables, charts, diagrams, and multi-column layouts.

---

## Key Capabilities

- **OCR-Free Visual Indexing:** Renders PDF pages via PyMuPDF and embeds page images directly with `colpali-engine` (`vidore/colqwen2-v1.0` or `vidore/colpali-v1.2`).
- **Fast Vector Retrieval:** Indexes page embeddings with **FAISS** and scores queries using late-interaction MaxSim matching.
- **Flexible Object Storage:** Supports **Local Disk Storage** (`LOCAL_STORAGE=true`, zero cloud setup) as well as **S3-compatible / Backblaze B2** object storage.
- **Modern Full-Stack UI:** Next.js 16 + Tailwind CSS + shadcn/ui dashboard featuring PDF ingestion, visual search with page previews, document library management, and storage analytics.

---

## How It Works

```
PDF Upload ──▶ PyMuPDF Page Rendering (PNG) ──▶ ColPali/ColQwen2 Visual Embeddings
                                                          │
User Query ──▶ Query Token Embeddings ──▶ FAISS + MaxSim Scoring ──▶ Top-K Page Previews
```

1. **Ingestion (`services/api/app/service/ingest.py`):** Uploaded PDFs are stored, rendered page-by-page at configurable DPI, and encoded into visual patch embeddings.
2. **Indexing (`services/api/app/repo/faiss_index.py`):** Page embeddings and document metadata are persisted and indexed for low-latency retrieval.
3. **Search (`services/api/app/service/search.py`):** Text queries are embedded by the vision-language model and matched against indexed PDF pages, returning ranked page thumbnails and document links.

---

## Project Structure

```text
01_colpali_visual_pdf_rag/
├── apps/web/              # Next.js 16 frontend (App Router, Tailwind, Playwright e2e)
├── services/api/          # FastAPI backend, ColPali engine, FAISS index, storage adapters
│   ├── app/
│   │   ├── config/        # Pydantic settings (.env)
│   │   ├── repo/          # ColPali, FAISS, PDF renderer, local/S3 storage
│   │   ├── runtime/       # FastAPI routers (documents, files, search, health)
│   │   └── service/       # Ingestion, search, metadata, and file business logic
│   └── main.py            # FastAPI entrypoint
├── packages/              # Shared workspace packages
├── scripts/               # Setup, doctor, and dev runner scripts
└── .env.example           # Environment configuration template
```

---

## Quickstart

### 1. Configure Environment

Copy `.env.example` to `.env`:

- **Local Mode (no cloud account required):**
  ```env
  LOCAL_STORAGE=true
  LOCAL_STORAGE_DIR=data/local_bucket
  COLPALI_MODEL=vidore/colqwen2-v1.0
  NEXT_PUBLIC_API_URL=http://localhost:8000
  API_CORS_ORIGIN_REGEX=^http://localhost:[0-9]+$
  ```
- **S3 / Backblaze B2 Mode:** Fill in `B2_APPLICATION_KEY_ID`, `B2_APPLICATION_KEY`, `B2_BUCKET_NAME`, and `B2_REGION`.

### 2. Install & Run

**Backend (Python 3.12 + `uv`):**
```bash
cd services/api
uv venv --python 3.12
uv pip install -r requirements.txt
.venv/bin/uvicorn main:app --reload --port 8000   # Windows: .venv\Scripts\uvicorn.exe main:app --reload --port 8000
```

**Frontend (Node 20+ & pnpm 9+):**
```bash
pnpm install
pnpm --filter @colpali-pdf-search/web dev
```

Open `http://localhost:3000` for the web app and `http://localhost:8000/docs` for the interactive API docs.

### 3. Developer & Verification Commands

- `pnpm run setup` — Bootstrap local environment
- `pnpm check:agent-docs` — Validate documentation & script references
- `pnpm contract:export` — Regenerate OpenAPI contract schema
- `pnpm contract:check` — Verify OpenAPI contract matches frontend types
- `pnpm verify` — Run all documentation, API, and web checks
- `pnpm verify:api` — Run backend lint, pytest, and structure checks
- `pnpm verify:web` — Run frontend lint, unit tests, typecheck, and build
- `pnpm verify:full` — Run full preflight, API, web, and E2E verification

---

## Tech Stack

- **Backend:** Python 3.12, FastAPI, Uvicorn, PyMuPDF, ColPali Engine, PyTorch, FAISS, Pydantic
- **Frontend:** Next.js 16, React 19, TypeScript, Tailwind CSS v4, TanStack Query, Recharts
- **Testing:** `pytest`, `ruff`, `vitest`, Playwright

---

## Author

- **Ayush Rathi** (M.Sc. Data Science, Manipal Academy of Higher Education)
- **GitHub:** [@Ayush-Rathi85](https://github.com/Ayush-Rathi85) · **LinkedIn:** [ayush-rathi04](https://www.linkedin.com/in/ayush-rathi04) · **Kaggle:** [ayushrathi47](https://www.kaggle.com/ayushrathi47)
