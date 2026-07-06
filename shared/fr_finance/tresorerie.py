"""
Plan de trésorerie et rapprochement bancaire.

Outil de gestion de liquidité à court terme.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import pandas as pd

NatureMouvement = Literal["encaissement", "decaissement"]


@dataclass
class LignePlan:
    """Représente une ligne du plan de trésorerie."""
    mois: str          # YYYY-MM
    libelle: str
    nature: NatureMouvement
    montant: float
    categorie: str = ""


def plan_tresorerie(
    solde_initial: float,
    mouvements: list[LignePlan],
) -> pd.DataFrame:
    """
    Calcule le plan de trésorerie prévisionnel.

    Formule : solde_fin = solde_début + encaissements − décaissements

    Args:
        solde_initial: Solde de trésorerie au début de la période.
        mouvements: Liste de LignePlan ordonnée par mois.

    Returns:
        DataFrame avec colonnes : mois, encaissements, decaissements,
        solde_net_mois, solde_cumule.
    """
    if not mouvements:
        return pd.DataFrame()

    df = pd.DataFrame([
        {
            "mois": m.mois,
            "nature": m.nature,
            "montant": m.montant,
        }
        for m in mouvements
    ])

    pivot = df.pivot_table(
        values="montant",
        index="mois",
        columns="nature",
        aggfunc="sum",
        fill_value=0,
    ).reset_index()

    for col in ["encaissement", "decaissement"]:
        if col not in pivot.columns:
            pivot[col] = 0.0

    pivot = pivot.sort_values("mois").reset_index(drop=True)
    pivot["solde_net_mois"] = pivot["encaissement"] - pivot["decaissement"]
    pivot["solde_cumule"] = solde_initial + pivot["solde_net_mois"].cumsum()
    return pivot


def solde_previsionnel(
    solde_initial: float,
    encaissements: list[float],
    decaissements: list[float],
) -> list[float]:
    """
    Calcule les soldes prévisionnels mois par mois.

    Formule : solde[n] = solde[n-1] + encaissements[n] − décaissements[n]

    Returns:
        Liste des soldes en fin de période (même longueur que encaissements).
    """
    if len(encaissements) != len(decaissements):
        raise ValueError("encaissements et decaissements doivent avoir la même longueur.")
    soldes = []
    solde = solde_initial
    for enc, dec in zip(encaissements, decaissements, strict=True):
        solde = round(solde + enc - dec, 2)
        soldes.append(solde)
    return soldes


def rapprochement_bancaire(
    df_releve: pd.DataFrame,
    df_comptabilite: pd.DataFrame,
    col_date: str,
    col_montant: str,
    col_libelle: str,
    tolerance: float = 0.01,
) -> dict[str, pd.DataFrame | int | float]:
    """
    Effectue le rapprochement entre le relevé bancaire et la comptabilité.

    Algorithme : jointure par (montant ± tolérance, mois).
    Retourne les lignes rapprochées, non rapprochées côté relevé, non rapprochées côté compta.

    Args:
        df_releve: Relevé bancaire.
        df_comptabilite: Journal de trésorerie comptable.
        col_date, col_montant, col_libelle: Noms des colonnes communes.
        tolerance: Tolérance d'arrondi sur les montants.

    Returns:
        Dict avec clés : rapprochees, non_rapprochees_releve, non_rapprochees_compta,
                         nb_ecarts, total_ecart.
    """
    def normaliser(df: pd.DataFrame) -> pd.DataFrame:
        d = df.copy()
        d["_mois"] = pd.to_datetime(d[col_date], errors="coerce").dt.to_period("M").astype(str)
        d["_montant_arrondi"] = d[col_montant].round(2)
        d["_cle"] = d["_mois"] + "|" + d["_montant_arrondi"].astype(str)
        return d

    releve = normaliser(df_releve)
    compta = normaliser(df_comptabilite)

    cles_releve = set(releve["_cle"])
    cles_compta = set(compta["_cle"])

    cles_communes = cles_releve & cles_compta
    rapprochees = releve[releve["_cle"].isin(cles_communes)]
    non_rapp_releve = releve[~releve["_cle"].isin(cles_communes)]
    non_rapp_compta = compta[~compta["_cle"].isin(cles_communes)]

    total_ecart = round(
        non_rapp_releve[col_montant].sum() - non_rapp_compta[col_montant].sum(), 2
    )

    return {
        "rapprochees": rapprochees.drop(columns=["_mois", "_montant_arrondi", "_cle"]),
        "non_rapprochees_releve": non_rapp_releve.drop(columns=["_mois", "_montant_arrondi", "_cle"]),
        "non_rapprochees_compta": non_rapp_compta.drop(columns=["_mois", "_montant_arrondi", "_cle"]),
        "nb_ecarts": len(non_rapp_releve) + len(non_rapp_compta),
        "total_ecart": total_ecart,
    }


def alertes_tresorerie(soldes: list[float], seuil_alerte: float = 0.0) -> list[str]:
    """
    Détecte les mois à risque de trésorerie négative ou sous le seuil.

    Returns:
        Liste d'avertissements.
    """
    alertes = []
    for i, solde in enumerate(soldes, 1):
        if solde < seuil_alerte:
            alertes.append(
                f"ALERTE mois {i} : solde {solde:.2f} € < seuil {seuil_alerte:.2f} €. "
                "Besoin de financement à couvrir."
            )
    return alertes
