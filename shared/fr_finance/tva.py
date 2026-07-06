"""
Calculs TVA française — déclarations CA3.

Taux légaux FR (2024) :
- Normal   : 20 %
- Intermédiaire : 10 %
- Réduit   : 5,5 %
- Super-réduit : 2,1 %
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import pandas as pd

TauxTVA = Literal["normal", "intermediaire", "reduit", "super_reduit"]

TAUX_TVA: dict[str, float] = {
    "normal": 0.20,
    "intermediaire": 0.10,
    "reduit": 0.055,
    "super_reduit": 0.021,
}


@dataclass
class LigneCA3:
    """Représente une ligne de la déclaration CA3."""
    taux: str
    base_ht: float
    tva_collectee: float
    tva_deductible: float = 0.0

    @property
    def tva_nette(self) -> float:
        return self.tva_collectee - self.tva_deductible

    @property
    def solde(self) -> str:
        return "crédit" if self.tva_nette < 0 else "paiement"


def tva_depuis_ht(montant_ht: float, taux: TauxTVA | float) -> float:
    """
    Calcule la TVA depuis un montant HT.

    Args:
        montant_ht: Montant hors taxes.
        taux: Clé de taux ('normal', 'intermediaire', etc.) ou taux décimal (ex: 0.20).

    Returns:
        Montant TVA.
    """
    t = TAUX_TVA[taux] if isinstance(taux, str) else taux
    return round(montant_ht * t, 2)


def ht_depuis_ttc(montant_ttc: float, taux: TauxTVA | float) -> float:
    """
    Extrait le montant HT depuis un TTC.

    Formule : HT = TTC / (1 + taux)
    """
    t = TAUX_TVA[taux] if isinstance(taux, str) else taux
    if 1 + t == 0:
        raise ValueError("Taux invalide.")
    return round(montant_ttc / (1 + t), 2)


def tva_depuis_ttc(montant_ttc: float, taux: TauxTVA | float) -> float:
    """
    Extrait la TVA depuis un TTC.

    Formule : TVA = TTC - HT = TTC × taux / (1 + taux)
    """
    t = TAUX_TVA[taux] if isinstance(taux, str) else taux
    return round(montant_ttc * t / (1 + t), 2)


def ca3_depuis_df(
    df: pd.DataFrame,
    col_ht: str,
    col_taux: str | None = None,
    taux_defaut: TauxTVA = "normal",
) -> pd.DataFrame:
    """
    Produit un résumé CA3 (TVA collectée par taux) depuis un DataFrame de ventes.

    Args:
        df: DataFrame avec colonnes montants HT et optionnellement taux TVA.
        col_ht: Nom de la colonne montant HT.
        col_taux: Nom de la colonne taux TVA (clés du dict TAUX_TVA). Si None, taux_defaut.
        taux_defaut: Taux à appliquer si col_taux est absent.

    Returns:
        DataFrame avec colonnes : taux, base_ht, tva_collectee, total_ttc.
    """
    df = df.copy()
    if col_taux is None or col_taux not in df.columns:
        df["_taux"] = taux_defaut
    else:
        df["_taux"] = df[col_taux]

    resultats = []
    for taux_cle, groupe in df.groupby("_taux"):
        taux_val = TAUX_TVA.get(str(taux_cle), 0.20)
        base = groupe[col_ht].sum()
        tva = round(base * taux_val, 2)
        resultats.append({
            "taux": taux_cle,
            "taux_pct": f"{taux_val * 100:.1f} %",
            "base_ht": base,
            "tva_collectee": tva,
            "total_ttc": round(base + tva, 2),
        })
    return pd.DataFrame(resultats)


def ca3_tva_deductible(
    df_achats: pd.DataFrame,
    col_ht: str,
    col_taux: str | None = None,
    taux_defaut: TauxTVA = "normal",
) -> float:
    """
    Calcule la TVA déductible totale depuis un DataFrame d'achats.

    Returns:
        Total TVA déductible.
    """
    if col_taux is None or col_taux not in df_achats.columns:
        df_achats = df_achats.copy()
        df_achats["_taux"] = taux_defaut
        col_taux = "_taux"
    return round(
        df_achats.apply(
            lambda r: tva_depuis_ht(r[col_ht], r[col_taux]), axis=1
        ).sum(), 2
    )


def tva_a_declarer(tva_collectee: float, tva_deductible: float) -> dict[str, float | str]:
    """
    Calcule le montant net à déclarer.

    Retourne solde (paiement ou crédit) et montant.
    """
    net = round(tva_collectee - tva_deductible, 2)
    return {
        "tva_collectee": tva_collectee,
        "tva_deductible": tva_deductible,
        "tva_nette": net,
        "type": "crédit de TVA" if net < 0 else "TVA à payer",
    }


def verifier_coherence_tva(montant_ht: float, montant_tva: float, taux: TauxTVA | float, tolerance: float = 0.02) -> list[str]:
    """
    Vérifie la cohérence HT + TVA calculée vs TVA déclarée.

    Retourne une liste d'avertissements.
    """
    t = TAUX_TVA[taux] if isinstance(taux, str) else taux
    tva_calculee = round(montant_ht * t, 2)
    ecart = abs(tva_calculee - montant_tva)
    if ecart > tolerance:
        return [f"INCOHÉRENCE TVA : calculée {tva_calculee:.2f} € ≠ déclarée {montant_tva:.2f} € (écart {ecart:.2f} €)"]
    return []
