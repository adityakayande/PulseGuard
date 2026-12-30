.PHONY: install test demo dashboard clean

install:
	python -m pip install -e ".[dev,dashboard]"

test:
	python -m pytest

demo:
	python -m pulseguard.cli --demo --output results/demo

dashboard:
	streamlit run app.py

clean:
	rm -rf .pytest_cache .ruff_cache build dist *.egg-info
