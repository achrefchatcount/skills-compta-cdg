"""
Amortissements et gestion des immobilisations — PCG (Plan Comptable Général).

Méthodes : linéaire (constant), dégressif (fiscal FR).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import pandas as pd

MethodeAmort = Literal["lineaire", "degressif"]

# Coefficients dégressifs fiscaux FR (article 39 A CGI)
COEFF_DEGRESSIF: dict[int, float] = {
    3: 1.25, 4: 1.25, 5: 1.75, 6: 1.75,
    7: 2.25, 8: 2.25, 9: 2.25, 10: 2.25,
}


@dataclass
class LigneAmortissement:
    """Représente une ligne annuelle du tableau d'amortissement."""
    annee: int
    valeur_debut: float
    dotation: float
    valeur_fin: float
    cumul_amort: float


@dataclass
class Immobilisation:
    """Décrit une immobilisation avec son plan d'amortissement."""
    libelle: str
    valeur_origine: float
    date_acquisition: str  # YYYY-MM-DD
    duree_ans: int
    methode: MethodeAmort = "lineaire"
    valeur_residuelle: float = 0.0
    tableau: list[LigneAmortissement] = field(default_factory=list, init=False)

    def __post_init__(self) -> None:
        self.tableau = calculer_tableau_amortissement(
            self.valeur_origine, self.duree_ans, self.methode, self.valeur_residuelle
        )


def taux_lineaire(duree_ans: int) -> float:
    """Calcule le taux d'amortissement linéaire. Formule : 1 / durée."""
    if duree_ans <= 0:
        raise ValueError("La durée doit être > 0.")
    return 1.0 / duree_ans


def taux_degressif(duree_ans: int) -> float:
    """
    Calcule le taux d'amortissement dégressif fiscal FR.

    Formule : taux_lineaire × coefficient_fiscal (article 39 A CGI).
    Coefficient selon durée : 3-4 ans=1,25 ; 5-6 ans=1,75 ; ≥7 ans=2,25.
    """
    coeff = COEFF_DEGRESSIF.get(duree_ans, 2.25 if duree_ans >= 7 else 1.25)
    return taux_lineaire(duree_ans) * coeff


def dotation_lineaire(valeur_amortissable: float, duree_ans: int) -> float:
    """Dotation annuelle linéaire constante."""
    return round(valeur_amortissable / duree_ans, 2)


def calculer_tableau_amortissement(
    valeur_origine: float,
    duree_ans: int,
    methode: MethodeAmort = "lineaire",
    valeur_residuelle: float = 0.0,
) -> list[LigneAmortissement]:
    """
    Calcule le tableau d'amortissement complet.

    Pour le dégressif : bascule en linéaire quand le linéaire restant ≥ dégressif.

    Returns:
        Liste de LigneAmortissement, une par année.
    """
    valeur_amort = valeur_origine - valeur_residuelle
    lignes: list[LigneAmortissement] = []
    vnc = valeur_origine
    cumul = 0.0

    t_lin = taux_lineaire(duree_ans)
    t_deg = taux_degressif(duree_ans) if methode == "degressif" else t_lin

    for annee in range(1, duree_ans + 1):
        restant = duree_ans - annee + 1
        if methode == "degressif":
            dot_deg = round(vnc * t_deg, 2)
            dot_lin = round((vnc - valeur_residuelle) / restant, 2) if restant > 0 else 0
            dotation = max(dot_deg, dot_lin)
        else:
            dotation = round(valeur_amort * t_lin, 2)

        # Dernière année : ajuster pour exactitude
        if annee == duree_ans:
            dotation = round(vnc - valeur_residuelle, 2)

        dotation = max(0.0, dotation)
        cumul = round(cumul + dotation, 2)
        vnc_fin = round(vnc - dotation, 2)
        lignes.append(LigneAmortissement(
            annee=annee,
            valeur_debut=round(vnc, 2),
            dotation=dotation,
            valeur_fin=vnc_fin,
            cumul_amort=cumul,
        ))
        vnc = vnc_fin

    return lignes


def valeur_nette_comptable(immo: Immobilisation, annee_courante: int) -> float:
    """
    Retourne la VNC à la fin d'une année donnée.

    Args:
        immo: L'immobilisation.
        annee_courante: Numéro d'année (1-based depuis acquisition).

    Returns:
        VNC (valeur nette comptable).
    """
    if annee_courante <= 0:
        return immo.valeur_origine
    idx = min(annee_courante, len(immo.tableau)) - 1
    return immo.tableau[idx].valeur_fin


def plus_value_cession(valeur_cession: float, vnc: float) -> dict[str, float | str]:
    """
    Calcule la plus ou moins-value de cession.

    Formule : résultat = prix de cession − VNC

    Returns:
        Dict avec resultat, type ('plus-value' ou 'moins-value').
    """
    resultat = round(valeur_cession - vnc, 2)
    return {
        "prix_cession": valeur_cession,
        "vnc": vnc,
        "resultat": resultat,
        "type": "plus-value" if resultat > 0 else ("moins-value" if resultat < 0 else "neutre"),
    }


def tableau_immobilisations_vers_df(immos: list[Immobilisation]) -> pd.DataFrame:
    """
    Convertit une liste d'immobilisations en DataFrame tableau des immobilisations.

    Colonnes : libelle, valeur_origine, date_acquisition, duree, methode,
               cumul_amort_total, vnc_finale.
    """
    lignes = []
    for immo in immos:
        derniere = immo.tableau[-1] if immo.tableau else None
        lignes.append({
            "libelle": immo.libelle,
            "valeur_origine": immo.valeur_origine,
            "date_acquisition": immo.date_acquisition,
            "duree_ans": immo.duree_ans,
            "methode": immo.methode,
            "cumul_amort": derniere.cumul_amort if derniere else 0.0,
            "vnc": derniere.valeur_fin if derniere else immo.valeur_origine,
        })
    return pd.DataFrame(lignes)
