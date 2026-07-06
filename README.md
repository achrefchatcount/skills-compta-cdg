# Skills Compta CDG — Bibliothèque de Skills Claude

Mono-repo de production pour les **Skills Claude** spécialisés en
**comptabilité française et contrôle de gestion** (Binomial).

## Skills disponibles

| Skill | Description | Statut |
|-------|------------|--------|
| `controle-gestion-compta` | Analyse fichiers financiers, KPI, livrables | ✅ v0.1.0 |
| `tva-france` | Déclaration TVA (CA3) | 🔜 Planifié |
| `immobilisations` | Amortissements, tableau des immobilisations | 🔜 Planifié |
| `tresorerie` | Plan de trésorerie, rapprochement bancaire | 🔜 Planifié |
| `consolidation` | Retraitements, périmètre groupe | 🔜 Planifié |

## Installation rapide

```bash
git clone https://github.com/binomial/skills-compta-cdg
cd skills-compta-cdg
make install
```

## Usage

### Charger un export comptable

```bash
python skills/controle-gestion-compta/scripts/charger_donnees.py \
    mon_export.csv --resume
```

### Exporter vers SQLite

```bash
python skills/controle-gestion-compta/scripts/charger_donnees.py \
    mon_export.csv --to-sqlite base.db --table factures
```

### Détecter les clés de jointure

```bash
python skills/controle-gestion-compta/scripts/jointures.py \
    factures.csv clients.xlsx
```

### Démo des indicateurs

```bash
python skills/controle-gestion-compta/scripts/indicateurs.py
```

## Développement

```bash
make install    # Installe + pre-commit
make test       # Lance pytest
make lint       # Vérifie le style
make validate   # Valide tous les skills
make package SKILL=controle-gestion-compta   # Crée le .skill
make package-all                             # Package tous les skills
```

## Ajouter un skill

```bash
python tools/new_skill.py mon-nouveau-skill "Description du skill"
```

Voir [docs/ajouter-un-skill.md](docs/ajouter-un-skill.md) pour le tutoriel complet.

## Architecture

Voir [docs/architecture.md](docs/architecture.md).

## Conventions métier

Voir [docs/conventions-metier.md](docs/conventions-metier.md).

## Contribution

Voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

MIT — voir [LICENSE](LICENSE).
