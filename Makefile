.PHONY: verify
verify:
	pytest -m ""
	python -m tools.check_migration