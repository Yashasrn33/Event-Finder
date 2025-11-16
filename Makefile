.PHONY: help install setup run test clean

help:
	@echo "Event Concierge Agent - Makefile Commands"
	@echo "=========================================="
	@echo "make install    - Install dependencies"
	@echo "make setup      - Setup environment (install + download models)"
	@echo "make run        - Run the FastAPI server"
	@echo "make example    - Run example script"
	@echo "make test       - Run tests"
	@echo "make clean      - Clean temporary files"

install:
	pip install -r requirements.txt

setup: install
	python -m spacy download en_core_web_sm
	@echo ""
	@echo "✅ Setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "  1. Create .env file with your SERP_API_KEY"
	@echo "  2. Run 'make run' to start the server"
	@echo "  3. Or run 'make example' to test with CLI"

run:
	python app.py

example:
	python example.py

test:
	@echo "Running configuration validation..."
	python config.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache .coverage htmlcov
	@echo "✅ Cleaned!"

