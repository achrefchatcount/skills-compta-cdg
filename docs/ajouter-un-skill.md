# Tutoriel — Ajouter un nouveau skill

## Exemple : skill `tva-france`

### Étape 1 — Scaffolder le skill

```bash
python tools/new_skill.py tva-france "Calcul TVA France : CA3, TVA collectée/déductible, contrôle cohérence"
```

Résultat :
```
skills/tva-france/
├── SKILL.md
├── scripts/
├── references/
├── assets/
└── tests/
    └── fixtures/
```

### Étape 2 — Rédiger SKILL.md

Ouvrir `skills/tva-france/SKILL.md` et remplir :
- `description` : couvrir tous les déclencheurs (mots-clés, types de fichiers)
- Workflow en étapes
- Format de réponse
- Références vers `references/`

### Étape 3 — Implémenter la logique dans shared/ (si nouveau code métier)

Si le skill a besoin de logique réutilisable :
```bash
# Créer shared/fr_finance/tva.py avec les formules TVA
# L'exporter dans shared/fr_finance/__init__.py
```

### Étape 4 — Scripts CLI

Créer `skills/tva-france/scripts/calculer_tva.py` qui importe depuis `shared/fr_finance/tva`.

### Étape 5 — Tests

```python
# skills/tva-france/tests/test_tva.py
from shared.fr_finance.tva import calculer_tva_collectee

def test_tva_20_pct():
    assert calculer_tva_collectee(100.0, 0.20) == 20.0
```

### Étape 6 — Valider et packager

```bash
make lint
make test
make validate
make package SKILL=tva-france
```

Le fichier `dist/tva-france.skill` est prêt à être distribué.
