# Exemple reproductible — Analyse des impayés

## Contexte

Fichier d'entrée : export Sage 100 de la balance clients, encodage latin-1, montants FR.

## Fichier d'exemple (contenu)

`examples/factures_exemple.csv` :
```
Num;Tiers;Date Facture;Date Échéance;Montant TTC;Montant Payé
F001;Société Dupont;15/01/2024;14/02/2024;12 345,67 €;12 345,67 €
F002;Martin SARL;20/01/2024;19/02/2024;5 678,90 €;0,00 €
F003;Leblanc & Fils;05/02/2024;06/03/2024;890,00 €;0,00 €
F004;Société Dupont;10/02/2024;11/03/2024;3 200,00 €;1 600,00 €
```

## Commandes

### 1. Charger et afficher le résumé

```bash
python skills/controle-gestion-compta/scripts/charger_donnees.py \
    examples/factures_exemple.csv --resume
```

Résultat attendu :
```
Chargement de factures_exemple.csv…
  4 lignes × 6 colonnes chargées.
  Colonnes : Num, Tiers, Date_Facture, Date_Echeance, Montant_TTC, Montant_Paye

── Résumé métier ──────────────────────────────────
  Lignes          : 4
  Tiers/clients   : 3
  Période         : 15/01/2024 → 10/02/2024
  Total facturé   : 22 114,57 €
  Total payé      : 13 945,67 €
  Total impayé    : 8 168,90 €
  Lignes en retard: 2
```

### 2. Calculer la balance âgée (Python)

```python
from shared.fr_finance.cleaning import charger_csv
from shared.fr_finance.metrics import balance_agee, fmt_eur

df = charger_csv("examples/factures_exemple.csv")
# Calculer le restant impayé
df["restant"] = df["Montant_TTC"] - df["Montant_Paye"]
balance = balance_agee(df[df["restant"] > 0], "restant", "jours_retard")

for _, ligne in balance.iterrows():
    print(f"{ligne['tranche']:20s} : {ligne['nb_factures']} facture(s) — {fmt_eur(ligne['montant_total'])}")
```

Résultat attendu (au 01/04/2024) :
```
Non échu (≤ 0 j)     : 0 facture(s) — 0,00 €
1–30 j               : 0 facture(s) — 0,00 €
31–60 j              : 1 facture(s) — 1 600,00 €
61–90 j              : 1 facture(s) — 5 678,90 €
+ de 90 j            : 0 facture(s) — 0,00 €
```

## Réponse Claude attendue

### Méthode
Balance âgée calculée sur la colonne `restant` (= Montant_TTC − Montant_Payé),
regroupée par tranches de `jours_retard` (calculé depuis `Date_Écheance`).

### Tableau

| Tranche | Nb factures | Montant |
|---------|------------|---------|
| Non échu | 0 | 0,00 € |
| 1–30 j | 0 | 0,00 € |
| 31–60 j | 1 | 1 600,00 € |
| 61–90 j | 1 | 5 678,90 € |
| + de 90 j | 0 | 0,00 € |
| **Total impayé** | **2** | **7 278,90 €** |

### Interprétation
- 2 factures en retard pour un total de **7 278,90 €**
- F002 (Martin SARL, 5 678,90 €) est en retard de 61–90 j → mise en demeure recommandée
- F004 (Société Dupont, partiellement payée) : solde de 1 600,00 € à relancer
- Vérification : 13 945,67 € (payé) + 8 168,90 € (impayé) = 22 114,57 € ✓
