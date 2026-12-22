# Architecture

FastAPI routes delegate to inventory, lead and recommendation services. NLP parsing is isolated in `app/services/nlp/` and ranking in `app/services/recommendation/`. SQLAlchemy models persist properties, leads and buyer feedback. React communicates with FastAPI under `/api`.

The NLP and recommendation components are replaceable/adaptable without moving logic into routes or `main.py`.
