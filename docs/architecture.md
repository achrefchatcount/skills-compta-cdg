# Architecture du dépôt

## Vue d'ensemble

```
skills-compta-cdg/
├── shared/fr_finance/    ← Source de vérité du code métier
├── skills/               ← Un dossier par skill Claude
├── tools/                ← Outillage (validate, package, new_skill)
├── docs/                 ← Documentation technique
└── examples/             ← Exemples reproductibles
```

## Flux de données

```
Export comptable (CSV/Excel sale)
        ↓
charger_donnees.py (CLI)
        ↓
shared/fr_finance/cleaning.py
  • Encodage → utf-8
  • Mojibake corrigé
  • Montants texte → float
  • Dates → ISO YYYY-MM-DD
  • Noms colonnes SQL-safe
  • jours_retard calculé
        ↓
shared/fr_finance/metrics.py
  • Marges (marge, taux_marge, taux_marque)
  • DSO, balance âgée
  • Écarts budgétaires
  • SIG (marge_commerciale, VA, EBE, BFR)
        ↓
Livrable (chat MD / Excel / PDF / Word)
```

## Décisions d'architecture

### Mono-repo vs multi-repo
Choix : mono-repo. Raison : les skills partagent du code métier (`shared/fr_finance`)
et évoluent ensemble. Un multi-repo fragmenterait la maintenance des formules PCG.

### Module shared inliné au packaging
Au lieu d'une dépendance PyPI, `package_skill.py` inline les modules `shared`
réellement utilisés. Raison : un `.skill` installé doit être autonome, sans
nécessiter le repo original.

### Formats de sortie via templates
Le gabarit `assets/modele_rapport.html` est le seul endroit où le CSS/style est
défini. Raison : centraliser la charte graphique, faciliter les mises à jour.

## Skills prévus (roadmap)

| Skill | Description |
|-------|------------|
| `controle-gestion-compta` | ✅ Implémenté |
| `tva-france` | Déclaration CA3, TVA collectée/déductible |
| `immobilisations` | Amortissements, plus-values, tableau des immobilisations |
| `tresorerie` | Plan de trésorerie, soldes bancaires, rapprochement |
| `consolidation` | Retraitements, éliminations, périmètre groupe |
