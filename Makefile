.PHONY: install test lint format validate package package-all clean help

PYTHON := python3
SKILL  ?= controle-gestion-compta

help:
	@echo "Commandes disponibles :"
	@echo "  make install                 Installe le projet et ses dépendances dev"
	@echo "  make test                    Lance pytest avec couverture"
	@echo "  make lint                    Vérifie le style (ruff + black --check)"
	@echo "  make format                  Reformate le code (black + ruff --fix)"
	@echo "  make validate                Valide tous les skills du dossier skills/"
	@echo "  make package SKILL=<nom>     Package un skill en .skill"
	@echo "  make package-all             Package tous les skills"
	@echo "  make clean                   Supprime les artefacts de build"

install:
	$(PYTHON) -m pip install -e ".[dev]"
	pre-commit install

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check shared/ skills/ tools/
	$(PYTHON) -m black --check shared/ skills/ tools/

format:
	$(PYTHON) -m ruff check --fix shared/ skills/ tools/
	$(PYTHON) -m black shared/ skills/ tools/

validate:
	$(PYTHON) tools/validate_skill.py

package:
	$(PYTHON) tools/package_skill.py skills/$(SKILL)

package-all:
	@for skill_dir in skills/*/; do \
		$(PYTHON) tools/package_skill.py $$skill_dir; \
	done

clean:
	rm -rf dist/ build/ .pytest_cache/ htmlcov/ .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete
