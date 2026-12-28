.PHONY: install run test
install:
	python -m pip install -e ".[test]"
run:
	python -m agentic_eval_bench.run

test:
	pytest
