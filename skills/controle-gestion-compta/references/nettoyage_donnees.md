# Référence — Nettoyage des données comptables françaises

## Cas particuliers

### Exports multi-feuilles Excel
Les exports Sage/Cegid génèrent parfois des fichiers Excel avec plusieurs onglets.
Utiliser `pd.read_excel(..., sheet_name=None)` pour lire toutes les feuilles,
puis concaténer ou traiter séparément selon le besoin.

### Balance âgée — précautions
- La colonne d'échéance peut s'appeler `Date_Echéance`, `Echeance`, `date_echeance`, etc.
  Le pattern `ch.ance` (regex) capture tous ces cas.
- `jours_retard = 0` signifie **pas encore échu**, pas **payé**. Une facture avec
  `jours_retard = 0` et `montant_impaye > 0` est une créance future, pas un impayé.
- Pour distinguer "échu non payé" de "non échu", croiser `jours_retard` avec le statut
  de paiement (`statut`, `regle`, `solde`, etc.).

### Colonnes de TVA
Les exports comptables incluent souvent des colonnes `Taux_TVA`, `Montant_TVA`,
`HT`, `TTC`. Ne jamais mélanger HT et TTC dans les calculs de marge.
Vérifier systématiquement : `montant_ttc ≈ montant_ht × (1 + taux_tva)`.

### Séparateurs décimaux mixtes
Certains exports mélangent `,` et `.` comme séparateur décimal selon les colonnes.
La fonction `_convertir_montant` gère ce cas en remplaçant `,` → `.` après
suppression des espaces (séparateurs de milliers).

### Encodages courants par logiciel
| Logiciel | Encodage fréquent |
|----------|------------------|
| Sage 100 | latin-1 / cp1252 |
| EBP      | utf-8 ou cp1252  |
| Cegid    | utf-8-sig        |
| Quadratus| latin-1          |
| ACD      | utf-8            |

### Doublons de colonnes
SQLite est insensible à la casse : `Mois` et `mois` seraient la même colonne.
La fonction `securiser_noms_colonnes` déduplique en insensible à la casse en
suffixant `_2`, `_3`, etc. Après normalisation, toujours vérifier les colonnes
`_2` pour s'assurer qu'elles ne contiennent pas des données critiques ignorées.
