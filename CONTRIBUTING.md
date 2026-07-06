# Guide de contribution

## Ajouter un nouveau skill

### 1. Scaffolder

```bash
python tools/new_skill.py <nom-skill> "Description courte"
# Exemple :
python tools/new_skill.py tva-france "Calcul et déclaration TVA française (CA3)"
```

Cela crée `skills/<nom-skill>/` avec la structure complète.

### 2. Remplir SKILL.md

Le frontmatter YAML **doit** contenir :
- `name` : identifiant kebab-case unique
- `description` : une description « pushy » couvrant tous les déclencheurs
  (fichiers d'entrée, questions métier, mots-clés, cas d'usage)

Longueur maximale : **500 lignes**.

### 3. Implémenter les scripts

Les scripts dans `scripts/` s'appuient sur `shared/fr_finance/`.
Ne pas dupliquer la logique métier — l'étendre si nécessaire dans `shared/`.

### 4. Écrire les tests

Chaque skill a ses propres tests dans `tests/`.
Fixtures dans `tests/fixtures/` : fichiers « sales » réalistes (mojibake, montants FR).

```bash
make test
```

### 5. Valider et packager

```bash
make lint
make validate
make package SKILL=<nom-skill>
```

### 6. Checklist PR

- [ ] `make lint && make test && make validate` passent
- [ ] CHANGELOG.md mis à jour
- [ ] Formules financières documentées avec source (PCG)
- [ ] Aucun chiffre inventé dans les tests

## Conventions

### Code Python
- Python ≥ 3.10, type hints partout, docstrings en français
- Ruff + Black (configurés dans `pyproject.toml`)
- Pas de `print()` dans les modules partagés (lever des exceptions à la place)

### Formules financières
- Source = PCG (Plan Comptable Général) ou usage professionnel FR établi
- Toujours préciser HT ou TTC
- Documenter le « sens » des écarts (favorable/défavorable)

### Sécurité des données
- Ne jamais logger de données client dans les tests
- Les fixtures utilisent des données fictives
- Anonymiser les messages d'erreur
