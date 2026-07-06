# Conventions métier et glossaire

## Règles d'or (non négociables)

1. **Aucun chiffre inventé** — Donnée manquante = le dire, jamais estimer
2. **Méthode toujours montrée** — Formule + colonnes utilisées
3. **Formats français** — `1 234,56 €` · `12,34 %` · `JJ/MM/AAAA`
4. **HT/TTC** — Ne jamais mélanger ; toujours préciser la base
5. **Validation expert-comptable** — Claude analyse, l'expert valide

## Glossaire

| Terme | Définition |
|-------|-----------|
| HT | Hors Taxes |
| TTC | Toutes Taxes Comprises |
| TVA | Taxe sur la Valeur Ajoutée |
| PCG | Plan Comptable Général |
| DSO | Days Sales Outstanding (délai moyen de recouvrement) |
| BFR | Besoin en Fonds de Roulement |
| EBE | Excédent Brut d'Exploitation |
| VA | Valeur Ajoutée |
| SIG | Soldes Intermédiaires de Gestion |
| CA | Chiffre d'Affaires |

## Pièges classiques

### Marge ≠ Marque
- **Taux de marge** : base = coût d'achat (référence acheteur)
- **Taux de marque** : base = prix de vente (référence distributeur)
- Pour PV=100, CA=75 : taux_marge=33,33 % vs taux_marque=25 %
- **Toujours préciser lequel on utilise dans les rapports**

### jours_retard = 0 ≠ payé
- `jours_retard = 0` signifie "pas encore échu"
- Une facture non échue avec solde > 0 est une créance future
- Pour identifier les impayés : croiser jours_retard avec le statut de paiement

### payé + impayé = facturé
- Cette égalité doit toujours être vérifiée
- Un écart indique : avoir non comptabilisé, ristourne, erreur de saisie

### HT vs TTC dans les marges
- Les marges se calculent **toujours en HT**
- Ne jamais calculer : (PV_TTC - CA_HT) → résultat faux

## Logiciels comptables FR et leurs exports

| Logiciel | Format d'export | Encodage fréquent | Séparateur |
|----------|----------------|------------------|------------|
| Sage 100 | CSV, Excel | cp1252 / latin-1 | ; |
| EBP | CSV | utf-8 | , ou ; |
| Cegid | CSV, Excel | utf-8-sig | ; |
| Quadratus | CSV | latin-1 | , |
| ACD | CSV, Excel | utf-8 | ; |
