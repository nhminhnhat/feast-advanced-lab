.PHONY: api ui help

help:
	@echo "Các lệnh chạy dự án:"
	@echo "  make api  : Khởi chạy FastAPI Backend"
	@echo "  make ui   : Khởi chạy Streamlit Frontend"

api:
	PYTHONPATH=. uv run python api/app.py
# Hoặc uv run python -m api.app
ui:
	PYTHONPATH=. uv run streamlit run ui/app.py
