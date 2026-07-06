---
name: paie-france
description: >
  Skill expert en paie française 2024. À utiliser pour : calcul bulletin de paie
  (cotisations salariales et patronales URSSAF 2024), net à payer, coût employeur,
  charges sociales, congés payés, masse salariale annuelle. Taux officiels 2024 :
  cadre et non-cadre, AGIRC-ARRCO, CSG/CRDS. Se déclenche sur : "bulletin de paie",
  "cotisations sociales", "charges patronales", "net à payer", "coût employeur",
  "URSSAF", "salaire brut/net", "charges salariales", "PMSS", "SMIC".
  NE PAS utiliser pour : déclarations DSN, contentieux prud'homal, accord de branche
  spécifique non documenté.
---

# Skill — Paie Française 2024

> **Important :** Taux URSSAF 2024 à titre indicatif. Vérifier la convention
> collective applicable et les taux AT/MP spécifiques à votre entreprise.

## Règles d'or

1. **Brut ≠ Net ≠ Coût employeur** — trois montants distincts.
2. **Plafond Sécu (PMSS 2024 : 3 864 €/mois)** — certaines cotisations sont plafonnées.
3. **CSG/CRDS** : assiette = brut × 98,25 % (abattement frais pro 1,75 %).
4. **Cadre vs Non-cadre** : AGIRC-ARRCO à taux différents + APEC pour cadres.

## Taux clés 2024

| Cotisation | Salarial | Patronal |
|-----------|---------|---------|
| Maladie | 0 % | 13,10 % |
| Vieillesse plafonnée | 6,90 % | 8,55 % |
| Chômage | 0 % | 4,05 % |
| CSG déductible | 6,75 % | — |
| CSG/CRDS non déductible | 3,45 % | — |

**PMSS 2024 : 3 864 €/mois | SMIC : 1 766,92 €/mois**

## Workflow

### Calcul d'un bulletin
```python
from shared.fr_finance.paie import calculer_bulletin
res = calculer_bulletin(3000.0, statut="non_cadre")
print(f"Net avant impôt : {res['net_avant_impot']} €")
print(f"Coût employeur  : {res['cout_employeur']} €")
```

### Masse salariale annuelle
```python
from shared.fr_finance.paie import charge_totale_annuelle
res = charge_totale_annuelle(3000.0, statut="non_cadre", nb_mois=12)
```

## Format de réponse chat

```
### Méthode
[Taux appliqués, statut, PMSS]

### Bulletin synthétique
| Élément | Salarial | Patronal |
|---------|---------|---------|
| Brut    | 3 000,00 € | 3 000,00 € |
| ...     | ...     | ...     |
| **Net/Coût** | **X €** | **Y €** |

### Interprétation
[Ratio net/brut, coût employeur, alertes]
```

## Ressources
- `references/paie_regles.md` : règles URSSAF, cotisations, délais
- `scripts/calculer_paie.py` : CLI
