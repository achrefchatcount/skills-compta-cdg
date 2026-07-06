# CLAUDE.md — Repo skills-compta-cdg (Binomial)

Instructions permanentes pour Claude Code dans ce dépôt.

## Contexte du projet

Mono-repo de **Skills Claude** spécialisés en comptabilité française et contrôle de gestion.
- Python 3.12, pandas 3.0, venv dans `.venv/`
- 9 skills opérationnels, 102+ tests, couverture 92 %
- Toute logique métier dans `shared/fr_finance/`

## Commandes essentielles

| Commande | Usage |
|---------|-------|
| `make test` | Lancer pytest (toujours après modification) |
| `make lint` | Ruff + black check |
| `make validate` | Valider tous les SKILL.md |
| `make package SKILL=<nom>` | Packager un skill |
| `python tools/new_skill.py <nom> "desc"` | Créer un nouveau skill |
| `python tools/pre_analyse.py fichier.csv` | Pré-analyser un fichier → JSON compact |

## Structure

```
shared/fr_finance/   ← TOUJOURS modifier ici (source de vérité)
skills/<nom>/
  SKILL.md           ← frontmatter name+description OBLIGATOIRE
  scripts/           ← CLIs qui importent depuis shared/
  references/        ← docs de référence métier
  tests/             ← pytest, fixtures réalistes
tools/
  pre_analyse.py     ← réduit tokens Claude de 60-80 %
  validate_skill.py  ← vérifie chaque SKILL.md
  package_skill.py   ← zippe + inline shared dans .skill
```

## Règles de code (non négociables)

1. **Aucun chiffre inventé** — toute valeur vient d'un calcul traçable.
2. **Type hints** sur toutes les fonctions.
3. **Docstrings en français** dans les modules shared.
4. **Tests systématiques** pour toute nouvelle formule financière.
5. **HT ≠ TTC** — toujours préciser la base dans les calculs de marge.
6. Après modification d'un module shared : `make test` obligatoire.
7. Nouveau skill = `python tools/new_skill.py` puis compléter le SKILL.md.

## Réduire les tokens Claude (workflow optimal)

**Avant de poser une question à Claude sur un fichier comptable :**
```bash
python tools/pre_analyse.py mon_fichier.csv --output context.json
```
Puis fournir `context.json` à Claude → réduction de 60-80 % des tokens.

**Pour ajouter un skill :**
1. `python tools/new_skill.py <nom> "description"`
2. Implémenter la logique dans `shared/fr_finance/<module>.py`
3. Écrire les tests dans `skills/<nom>/tests/`
4. `make lint && make test && make validate`
5. `make package SKILL=<nom>`

## Skills disponibles

| Skill | Domaine |
|-------|---------|
| `controle-gestion-compta` | Analyse financière, KPIs, SIG |
| `tva-france` | TVA collectée/déductible, CA3 |
| `immobilisations` | Amortissements linéaire/dégressif, VNC |
| `tresorerie` | Plan de trésorerie, rapprochement bancaire |
| `consolidation` | Périmètre, goodwill, intégration globale |
| `paie-france` | Bulletin de paie, charges sociales 2024 |
| `analyse-financiere` | Ratios liquidité/solvabilité/rentabilité |
| `rh-france` | Masse salariale, turnover, absentéisme |
| `budget-previsions` | Budget vs réel, rolling forecast, KPIs |

## Pièges à éviter

- Ne pas modifier les scripts `skills/*/scripts/` sans modifier `shared/` en premier
- Ne pas créer de fichier de données réelles dans `tests/fixtures/` (RGPD)
- Ne pas lever des exceptions dans `cleaning.py` pour les données manquantes — retourner NaN
- Le `__all__` de `shared/fr_finance/__init__.py` doit être complet après chaque ajout
