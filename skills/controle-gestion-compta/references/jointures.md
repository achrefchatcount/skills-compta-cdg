# Référence — Procédure de jointure entre fichiers comptables

## Algorithme de détection automatique

1. **Extraire** les valeurs uniques de chaque colonne (normalisées en str, plafonnées à 1000).
2. **Ignorer** les colonnes à cardinalité < 5 (colonnes booléennes, statuts à 2-3 valeurs).
3. **Calculer** le ratio : `|intersection| / min(|A|, |B|)`.
4. **Retenir** si ratio ≥ 0.5.
5. **Booster** les colonnes dont le nom ressemble à une clé métier :
   `id`, `ref`, `reference`, `code`, `num`, `numero`, `key`, `cle`, `sku`, `ean`, `isbn`, `siren`, `siret`
6. **Trier** par (score_clé, ratio, taille_intersection) décroissant.
7. **Exposer** au maximum 5 candidats.

## Cas où aucune clé n'est trouvée

Si aucun candidat ne dépasse le seuil de 50 %, **ne pas effectuer de jointure**.
Afficher les colonnes disponibles des deux fichiers et demander à l'utilisateur
quelle colonne correspond à quelle autre.

Exemple de message :
> Aucune clé fiable détectée entre `factures.csv` et `clients.xlsx`.
> Colonnes de factures : `num_facture`, `code_client`, `montant_ht`, …
> Colonnes de clients : `identifiant`, `raison_sociale`, `siren`, …
> Quelle colonne de factures correspond à quelle colonne de clients ?

## Vérification après jointure — produit cartésien

Après toute jointure, recompter les lignes :
- Si `nb_lignes_après > max(nb_lignes_avant_a, nb_lignes_avant_b) × 1.1`
  → **alerte produit cartésien** : les montants peuvent être multipliés artificiellement.

**Cause fréquente :** la clé de jointure n'est pas unique dans l'un des fichiers.
**Solution :** dédupliquer avant jointure ou utiliser une agrégation.

## Exemple typique

Jointure `factures.csv` (colonne `code_client`) ↔ `clients.xlsx` (colonne `id_client`) :
- 500 factures × 120 clients → résultat attendu ≤ 500 lignes
- Si résultat > 550 lignes : produit cartésien probable, vérifier l'unicité de `id_client`

## Colonnes à exclure de la détection

- Colonnes numériques génériques (montants, quantités) : risque de faux positifs
  (`cout` et `prix` peuvent avoir des valeurs communes sans être des clés)
- Le boost des colonnes nommées `id_*`, `ref_*`, `code_*`, etc. évite ce problème
  en faisant remonter les vraies clés
