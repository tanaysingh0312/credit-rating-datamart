.PHONY: backend frontend test lint build etl clean

backend:
	cd backend && .venv/Scripts/python -m uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

test:
	cd backend && pytest -v

lint:
	cd backend && ruff check app tests
	cd frontend && npm run lint

build:
	cd frontend && npm run build

etl:
	cd backend && python -m app.etl.etl_runner

clean:
	rm -rf backend/data/*.db backend/.pytest_cache backend/.ruff_cache frontend/dist
