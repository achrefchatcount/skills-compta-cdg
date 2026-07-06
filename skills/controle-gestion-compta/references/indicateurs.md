# Référence — Catalogue des indicateurs financiers

## Règle fondamentale : HT vs TTC
Les marges se calculent **toujours en HT**. Ne jamais mélanger HT et TTC.

---

## Marges

### Taux de marge vs Taux de marque — le piège classique

| Indicateur | Formule | Base de référence |
|-----------|---------|------------------|
| Taux de marge | (PV_HT − CA_HT) / CA_HT | Le **coût** d'achat |
| Taux de marque | (PV_HT − CA_HT) / PV_HT | Le **prix** de vente |

**Exemple chiffré :**
- Prix de vente HT : 100 €
- Coût d'achat HT : 75 €
- Marge brute : 25 €
- Taux de marge : 25/75 = **33,33 %**
- Taux de marque : 25/100 = **25,00 %**

Un taux de marge de 33 % ≠ un taux de marque de 33 %.
Toujours préciser lequel on utilise dans les rapports.

### Alertes automatiques
- Marge négative → coût supérieur au prix de vente → vérifier les données
- Marge > 100 % (taux de marge) → données probablement erronées

---

## DSO (Days Sales Outstanding)

**Formule :** `DSO = (créances clients / CA TTC) × jours_période`

**Interprétation :**
- DSO < 30 j : excellent (paiement comptant ou très rapide)
- DSO 30–45 j : standard (conditions paiement à 30 j)
- DSO 45–60 j : à surveiller
- DSO > 60 j : problème de recouvrement potentiel

---

## Balance âgée

| Tranche | Signification |
|---------|--------------|
| Non échu (≤ 0 j) | Créances futures, pas encore arrivées à échéance |
| 1–30 j | Retard court, à relancer |
| 31–60 j | Retard modéré, mise en demeure recommandée |
| 61–90 j | Retard important, procédure à envisager |
| + de 90 j | Créance douteuse, provision possible |

---

## Écarts budgétaires

**Formules :**
- `écart_valeur = réel − budget`
- `écart_pct = écart_valeur / budget`

**Sens :**
- **Charge** : écart négatif (sous le budget) = **favorable**
- **Produit/CA** : écart positif (au-dessus du budget) = **favorable**

**Exemple charge :**
- Budget charges de personnel : 10 000 €
- Réel : 9 500 €
- Écart : −500 € (−5 %) → **favorable** (on a dépensé moins que prévu)

**Exemple CA :**
- Budget CA : 100 000 €
- Réel : 105 000 €
- Écart : +5 000 € (+5 %) → **favorable** (on a vendu plus que prévu)

---

## Soldes Intermédiaires de Gestion (SIG — PCG)

```
Marge commerciale = Ventes marchandises − Coût d'achat des marchandises vendues
Valeur ajoutée    = Marge commerciale + Production − Consommations externes
EBE               = VA + Subventions exploitation − Impôts et taxes − Charges personnel
BFR               = Stocks + Créances exploitation − Dettes exploitation
```

**BFR :**
- BFR > 0 : besoin de financement (à couvrir par le fonds de roulement)
- BFR < 0 : ressource (cas fréquent dans la grande distribution)
- BFR = 0 : équilibre

---

## Vérification de cohérence

Toujours vérifier : **payé + impayé = facturé** (tolérance centimes).
Si cette égalité n'est pas respectée, il y a probablement un problème de données
(avoir non comptabilisé, ristourne manquante, etc.).
