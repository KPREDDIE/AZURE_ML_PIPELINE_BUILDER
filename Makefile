.PHONY: smoke lint submit-pipeline
smoke:
	python -m pytest -q -s tests
lint:
	python -m compileall -q src tests
submit-pipeline:
	az ml job create --file src/pipeline/pipeline.yml --stream

.PHONY: docker-smoke
docker-smoke:
	python scripts/docker_smoke.py
