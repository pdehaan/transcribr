main:
		uv run main.py

transcribr:
		uv run transcribr.py

format:
		uv run ruff check --fix .
		uv format --preview-features format
