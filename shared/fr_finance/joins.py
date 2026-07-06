"""
Détection automatique de clés de jointure entre DataFrames.

Algorithme : comparaison d'intersections de valeurs uniques normalisées,
avec boost pour les colonnes dont le nom ressemble à un identifiant métier.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import pandas as pd

# ── Constantes ───────────────────────────────────────────────────────────────

_CARDINALITE_MIN = 5
_SEUIL_RATIO = 0.5
_MAX_UNIQUES = 1000
_MAX_CANDIDATS = 5

# Boost pour colonnes dont le nom ressemble à une vraie clé métier
_PATTERN_CLE_METIER = re.compile(
    r"(^|_)(id|ref|reference|code|num|numero|key|cle|sku|ean|isbn|siren|siret)(_|$)",
    re.IGNORECASE,
)


# ── Dataclass résultat ───────────────────────────────────────────────────────

@dataclass
class CandidatJointure:
    """Décrit un candidat de clé de jointure entre deux DataFrames."""

    col_gauche: str
    col_droite: str
    ratio: float
    taille_intersection: int
    est_cle_metier: bool
    score: float = field(init=False)

    def __post_init__(self) -> None:
        self.score = (1.0 if self.est_cle_metier else 0.0) + self.ratio

    def __repr__(self) -> str:
        tag = " [clé métier]" if self.est_cle_metier else ""
        return (
            f"CandidatJointure({self.col_gauche!r} ↔ {self.col_droite!r}, "
            f"ratio={self.ratio:.2f}, intersection={self.taille_intersection}{tag})"
        )


# ── Fonction principale ──────────────────────────────────────────────────────

def detecter_cles_jointure(
    df_gauche: pd.DataFrame,
    df_droite: pd.DataFrame,
    nom_gauche: str = "gauche",
    nom_droite: str = "droite",
) -> list[CandidatJointure]:
    """
    Détecte les meilleures clés de jointure entre deux DataFrames.

    Algorithme :
    1. Pour chaque paire de colonnes (une par DataFrame) :
       - Ignorer les colonnes à cardinalité < 5.
       - Normaliser les valeurs en str, plafonner à 1000 uniques.
       - Calculer ratio = |intersection| / min(|A|, |B|).
       - Retenir si ratio ≥ 0.5.
    2. Booster les colonnes dont le nom matche un pattern d'identifiant métier.
    3. Trier par (score, ratio, taille_intersection) décroissant.
    4. Retourner au maximum 5 candidats.

    Si aucune clé fiable : retourne une liste vide (NE PAS inventer de jointure).

    Args:
        df_gauche: Premier DataFrame.
        df_droite: Second DataFrame.
        nom_gauche: Nom du premier fichier (pour les messages d'erreur).
        nom_droite: Nom du second fichier (pour les messages d'erreur).

    Returns:
        Liste triée de CandidatJointure (au plus _MAX_CANDIDATS éléments).
    """
    uniques_g = _extraire_uniques(df_gauche)
    uniques_d = _extraire_uniques(df_droite)

    candidats: list[CandidatJointure] = []

    for col_g, vals_g in uniques_g.items():
        for col_d, vals_d in uniques_d.items():
            if len(vals_g) < _CARDINALITE_MIN or len(vals_d) < _CARDINALITE_MIN:
                continue

            intersection = vals_g & vals_d
            taille_inter = len(intersection)
            if taille_inter == 0:
                continue

            ratio = taille_inter / min(len(vals_g), len(vals_d))
            if ratio < _SEUIL_RATIO:
                continue

            est_cle = _est_cle_metier(col_g) or _est_cle_metier(col_d)
            candidats.append(
                CandidatJointure(
                    col_gauche=col_g,
                    col_droite=col_d,
                    ratio=ratio,
                    taille_intersection=taille_inter,
                    est_cle_metier=est_cle,
                )
            )

    candidats.sort(key=lambda c: (c.score, c.ratio, c.taille_intersection), reverse=True)
    return candidats[:_MAX_CANDIDATS]


def rapport_jointure(
    df_gauche: pd.DataFrame,
    df_droite: pd.DataFrame,
    candidat: CandidatJointure,
) -> dict[str, int | str]:
    """
    Effectue la jointure et vérifie l'absence de produit cartésien.

    Args:
        df_gauche: Premier DataFrame.
        df_droite: Second DataFrame.
        candidat: Clé de jointure à utiliser.

    Returns:
        Dictionnaire avec nb_lignes_avant_g, nb_lignes_avant_d, nb_lignes_apres,
        alerte_cartesien.
    """
    nb_avant_g = len(df_gauche)
    nb_avant_d = len(df_droite)

    joint = df_gauche.merge(
        df_droite,
        left_on=candidat.col_gauche,
        right_on=candidat.col_droite,
        how="inner",
    )
    nb_apres = len(joint)

    alerte = ""
    max_attendu = max(nb_avant_g, nb_avant_d)
    if nb_apres > max_attendu * 1.1:
        alerte = (
            f"ALERTE PRODUIT CARTÉSIEN : {nb_apres} lignes après jointure "
            f"vs max({nb_avant_g}, {nb_avant_d}) = {max_attendu} avant. "
            "Les montants peuvent être multipliés artificiellement."
        )

    return {
        "nb_lignes_avant_g": nb_avant_g,
        "nb_lignes_avant_d": nb_avant_d,
        "nb_lignes_apres": nb_apres,
        "alerte_cartesien": alerte,
    }


# ── Utilitaires internes ─────────────────────────────────────────────────────

def _extraire_uniques(df: pd.DataFrame) -> dict[str, set[str]]:
    """
    Extrait les valeurs uniques normalisées de chaque colonne.

    Plafonnées à _MAX_UNIQUES pour éviter les comparaisons coûteuses.
    """
    resultat: dict[str, set[str]] = {}
    for col in df.columns:
        vals = df[col].dropna().astype(str).str.strip().unique()
        if len(vals) >= _CARDINALITE_MIN:
            resultat[col] = set(vals[:_MAX_UNIQUES])
    return resultat


def _est_cle_metier(nom_col: str) -> bool:
    """Retourne True si le nom de la colonne ressemble à un identifiant métier."""
    return bool(_PATTERN_CLE_METIER.search(nom_col))
