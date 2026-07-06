"""
Consolidation comptable — PCG (Plan Comptable Général).

Opérations : retraitements, éliminations, écarts d'acquisition, périmètre.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import pandas as pd

TypeConsolidation = Literal["integration_globale", "integration_proportionnelle", "mise_en_equivalence"]


@dataclass
class EntiteConsolidee:
    """Décrit une entité dans le périmètre de consolidation."""
    nom: str
    siren: str
    pourcentage_controle: float   # % de droits de vote
    pourcentage_interet: float    # % d'intérêt économique
    type_consolidation: TypeConsolidation
    devise: str = "EUR"
    taux_change: float = 1.0      # vs EUR


def determiner_methode(pct_controle: float) -> TypeConsolidation:
    """
    Détermine la méthode de consolidation selon le pourcentage de contrôle.

    Règles CRC 99-02 / IFRS 10 :
    - > 50 % droits de vote : intégration globale
    - 20 % à 50 % : mise en équivalence (influence notable)
    - < 20 % : hors périmètre (actif financier)

    Intégration proportionnelle : entités sous contrôle conjoint (JV).
    """
    if pct_controle > 0.50:
        return "integration_globale"
    elif pct_controle >= 0.20:
        return "mise_en_equivalence"
    else:
        raise ValueError(
            f"Entité avec {pct_controle*100:.1f} % de contrôle : hors périmètre de consolidation."
        )


def ecart_acquisition(
    prix_achat: float,
    quote_part_actif_net: float,
) -> dict[str, float | str]:
    """
    Calcule l'écart d'acquisition (goodwill).

    Formule : écart = prix d'achat − quote-part de l'actif net réévalué

    Si positif : goodwill (à amortir ou tester dépréciation).
    Si négatif : badwill (à analyser, souvent produit exceptionnel).
    """
    ecart = round(prix_achat - quote_part_actif_net, 2)
    return {
        "prix_achat": prix_achat,
        "quote_part_actif_net": quote_part_actif_net,
        "ecart": ecart,
        "type": "goodwill" if ecart > 0 else ("badwill" if ecart < 0 else "neutre"),
    }


def eliminer_operations_intragroupe(
    df: pd.DataFrame,
    col_tiers: str,
    col_montant: str,
    entites_groupe: set[str],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Sépare les opérations intra-groupe des opérations avec tiers externes.

    Les transactions entre entités du groupe doivent être éliminées en consolidation.

    Args:
        df: DataFrame de transactions.
        col_tiers: Colonne identifiant le tiers (SIREN ou nom).
        col_montant: Colonne montant.
        entites_groupe: Ensemble des identifiants des entités du groupe.

    Returns:
        Tuple (df_intra, df_externe).
    """
    masque_intra = df[col_tiers].isin(entites_groupe)
    return df[masque_intra].copy(), df[~masque_intra].copy()


def consolider_bilans(
    bilans: list[dict[str, float]],
    entites: list[EntiteConsolidee],
) -> dict[str, float]:
    """
    Consolide plusieurs bilans selon la méthode de chaque entité.

    Intégration globale : 100 % des actifs/passifs + intérêts minoritaires.
    Mise en équivalence : remplace l'actif 'Titres de participation' par la VNC.

    Args:
        bilans: Liste de dicts {poste: montant} par entité.
        entites: Méta-données de consolidation par entité.

    Returns:
        Bilan consolidé (dict poste → montant).
    """
    consolide: dict[str, float] = {}
    interets_minoritaires = 0.0

    for bilan, entite in zip(bilans, entites, strict=False):
        if entite.type_consolidation == "integration_globale":
            part_minoritaire = 1.0 - entite.pourcentage_interet
            for poste, montant in bilan.items():
                consolide[poste] = consolide.get(poste, 0.0) + round(montant * entite.taux_change, 2)
            interets_minoritaires += round(
                bilan.get("capitaux_propres", 0.0) * part_minoritaire, 2
            )
        elif entite.type_consolidation == "mise_en_equivalence":
            val = round(
                bilan.get("capitaux_propres", 0.0) * entite.pourcentage_interet, 2
            )
            consolide["titres_mise_equivalence"] = (
                consolide.get("titres_mise_equivalence", 0.0) + val
            )

    consolide["interets_minoritaires"] = round(interets_minoritaires, 2)
    return consolide


def perimetre_vers_df(entites: list[EntiteConsolidee]) -> pd.DataFrame:
    """Convertit le périmètre de consolidation en DataFrame."""
    return pd.DataFrame([
        {
            "nom": e.nom,
            "siren": e.siren,
            "pct_controle": f"{e.pourcentage_controle * 100:.1f} %",
            "pct_interet": f"{e.pourcentage_interet * 100:.1f} %",
            "methode": e.type_consolidation,
            "devise": e.devise,
        }
        for e in entites
    ])
