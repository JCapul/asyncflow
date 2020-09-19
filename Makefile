.PHONY: clean clean-test clean-pyc clean-build docs help venv
.DEFAULT_GOAL := help

define BROWSER_PYSCRIPT
import os, webbrowser, sys

try:
	from urllib import pathname2url
except:
	from urllib.request import pathname2url

webbrowser.open("file://" + pathname2url(os.path.abspath(sys.argv[1])))
endef
export BROWSER_PYSCRIPT

define PRINT_HELP_PYSCRIPT
import re, sys

for line in sys.stdin:
	match = re.match(r'^([a-zA-Z_-]+):.*?## (.*)$$', line)
	if match:
		target, help = match.groups()
		print("%-20s %s" % (target, help))
endef
export PRINT_HELP_PYSCRIPT

BROWSER := python -c "$$BROWSER_PYSCRIPT"

help:
	@python -c "$$PRINT_HELP_PYSCRIPT" < $(MAKEFILE_LIST)

clean-all: clean clean-venv ## purge repository from all development artifacts

clean-venv: ## remove virtualenv
	rm -rf .venv/
	rm venv

clean: clean-build clean-py clean-test ## remove build, test, coverage and python artifacts

clean-build: ## remove build artifacts
	rm -fr build/
	rm -fr dist/
	rm -fr .eggs/
	find . -path .venv -prune -name '*.egg-info' -exec rm -fr {} +
	find . -path .venv -prune -name '*.egg' -exec rm -f {} +

clean-py: ## remove python file artifacts
	find . -name '*.pyc' -exec rm -f {} +
	find . -name '*.pyo' -exec rm -f {} +
	find . -name '*~' -exec rm -f {} +
	find . -name '__pycache__' -exec rm -fr {} +

clean-test: ## remove test and coverage artifacts
	rm -fr .tox/
	rm -f .coverage*
	rm -fr htmlcov/
	rm -fr .pytest_cache

venv: ## create a virtualenv for local development
	python3.8 -m venv .venv/asyncflow
	.venv/asyncflow/bin/python -m pip install --upgrade pip
	.venv/asyncflow/bin/python -m pip install -r requirements_dev.txt
	.venv/asyncflow/bin/python -m pip install -e .
	echo ". .venv/asyncflow/bin/activate" > venv && chmod +x ./venv

fmt: ## code auto-formatting with black
	black asyncflow tests

lint: ## check style with pylint
	pylint asyncflow tests

test: ## run tests with current python
	pytest -s -v --cache-clear

test-all: ## run test suite on all python versions defined with tox
	tox

coverage: ## check code coverage with current python
	coverage run --source asyncflow -m pytest
	coverage report -m
	coverage html
	$(BROWSER) htmlcov/index.html

docs: ## generate Sphinx HTML documentation, including API docs
	rm -f docs/asyncflow.rst
	rm -f docs/modules.rst
	sphinx-apidoc -o docs/ asyncflow
	$(MAKE) -C docs clean
	$(MAKE) -C docs html
	$(BROWSER) docs/_build/html/index.html

servedocs: docs ## compile the docs watching for changes
	watchmedo shell-command -p '*.rst' -c '$(MAKE) -C docs html' -R -D .

dist: clean ## builds source and wheel package
	python setup.py sdist
	#python setup.py bdist_wheel
	pex -o dist/asyncflow.pex -c asyncflow --disable-cache .
	ls -l dist

	
