# Thrift Flip Ledger

Track secondhand finds from purchase to sale and see which categories, sources and platforms make money.
React + Vite front end, FastAPI + SQLAlchemy back end.

## Run it
Needs Python 3.10+ and Node 20.19+ or 22.12+.

Back end (terminal 1):

    cd backend
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Front end (terminal 2):

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173. Tests: `cd backend && python -m pytest`.

SQLite is the default. For PostgreSQL set `DATABASE_URL=postgresql+psycopg://user:pass@host/db`.

## Artwork
See [docs/ART_GUIDE.md](docs/ART_GUIDE.md).

## How profit works
- Money is stored as integer cents.
- Sold: price + shipping charged - fees - shipping paid - supplies - item cost.
- Returned: assumes a full refund including platform fees; shipping paid and supplies are lost.
- CSV import reads `name,category,source,cost,acquired` (date as YYYY-MM-DD). It does not restore sales.

## Known limits / next steps
- No relisting after a return, and no editing of items or sales
- No bundle cost splitting, time tracking or stale listing alerts
- One session per user; tokens do not expire and are kept in localStorage
- No rate limiting or database migrations; add these before a public deployment
- Photo URLs are unguessable but not access controlled
