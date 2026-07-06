"""
Budget prévisionnel et suivi des réalisations.

Comparaison budget vs réel, rolling forecast, alertes de dérive.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import pandas as pd

TypeLigne = Literal["produit", "charge", "investissement"]
SensEcart = Literal["favorable", "defavorable", "neutre"]


@dataclass
class LigneBudget:
    """Représente une ligne budgétaire avec son réalisé."""
    code: str
    libelle: str
    type_ligne: TypeLigne
    budget: float
    realise: float = 0.0
    periode: str = ""   # YYYY-MM ou YYYY

    @property
    def ecart_valeur(self) -> float:
        return round(self.realise - self.budget, 2)

    @property
    def ecart_pct(self) -> float:
        if self.budget == 0:
            return 0.0
        return round(self.ecart_valeur / abs(self.budget), 4)

    @property
    def sens(self) -> SensEcart:
        if self.ecart_valeur == 0:
            return "neutre"
        if self.type_ligne == "produit":
            return "favorable" if self.ecart_valeur > 0 else "defavorable"
        else:  # charge ou investissement
            return "favorable" if self.ecart_valeur < 0 else "defavorable"


def analyse_budget(lignes: list[LigneBudget]) -> dict[str, float | list]:
    """
    Analyse complète du budget : écarts globaux et par type.

    Returns:
        Dict avec total_budget, total_realise, ecart_global, alertes,
        detail_par_type, lignes_critiques (écart > 10 %).
    """
    total_budget = round(sum(lb.budget for lb in lignes), 2)
    total_realise = round(sum(lb.realise for lb in lignes), 2)
    ecart_global = round(total_realise - total_budget, 2)

    alertes: list[str] = []
    lignes_critiques: list[dict] = []
    detail: dict[str, dict[str, float]] = {}

    for ligne in lignes:
        t = ligne.type_ligne
        if t not in detail:
            detail[t] = {"budget": 0.0, "realise": 0.0}
        detail[t]["budget"] = round(detail[t]["budget"] + ligne.budget, 2)
        detail[t]["realise"] = round(detail[t]["realise"] + ligne.realise, 2)

        if abs(ligne.ecart_pct) > 0.10 and ligne.budget != 0:
            lignes_critiques.append({
                "code": ligne.code,
                "libelle": ligne.libelle,
                "ecart_pct": ligne.ecart_pct,
                "sens": ligne.sens,
            })
            if ligne.sens == "defavorable":
                alertes.append(
                    f"ALERTE {ligne.libelle} : écart {ligne.ecart_pct:.1%} "
                    f"({ligne.ecart_valeur:+.0f} €) — {ligne.sens}"
                )

    return {
        "total_budget": total_budget,
        "total_realise": total_realise,
        "ecart_global": ecart_global,
        "taux_realisation": round(total_realise / total_budget, 4) if total_budget else 0.0,
        "detail_par_type": detail,
        "lignes_critiques": sorted(lignes_critiques, key=lambda x: abs(x["ecart_pct"]), reverse=True),
        "alertes": alertes,
    }


def rolling_forecast(
    realise_ytd: list[float],
    budget_mensuel: float,
    nb_mois_restants: int,
) -> dict[str, float]:
    """
    Calcule le rolling forecast (prévision de fin d'année révisée).

    Méthode : réalisé YTD + (budget mensuel × mois restants).

    Args:
        realise_ytd: Réalisations mois par mois depuis le début de l'année.
        budget_mensuel: Budget mensuel moyen.
        nb_mois_restants: Mois restants dans l'exercice.

    Returns:
        Dict avec realise_ytd_total, forecast_restant, total_forecast_annuel.
    """
    ytd = round(sum(realise_ytd), 2)
    forecast_restant = round(budget_mensuel * nb_mois_restants, 2)
    return {
        "realise_ytd": ytd,
        "forecast_restant": forecast_restant,
        "total_forecast_annuel": round(ytd + forecast_restant, 2),
        "nb_mois_ecoules": len(realise_ytd),
        "nb_mois_restants": nb_mois_restants,
    }


def budget_vers_df(lignes: list[LigneBudget]) -> pd.DataFrame:
    """Convertit les lignes budgétaires en DataFrame."""
    return pd.DataFrame([
        {
            "code": lb.code,
            "libelle": lb.libelle,
            "type": lb.type_ligne,
            "periode": lb.periode,
            "budget": lb.budget,
            "realise": lb.realise,
            "ecart_valeur": lb.ecart_valeur,
            "ecart_pct": f"{lb.ecart_pct:.1%}",
            "sens": lb.sens,
        }
        for lb in lignes
    ])


def kpi_dashboard(
    ca_reel: float, ca_budget: float,
    charges_reelles: float, charges_budget: float,
    tresorerie: float,
    effectif: int,
) -> dict[str, float | str]:
    """
    Produit un tableau de bord synthétique des KPIs clés.

    Returns:
        Dict avec KPIs formatés pour affichage rapide.
    """
    from .analyse_financiere import marge_nette
    from .metrics import fmt_eur, fmt_pct

    resultat_reel = round(ca_reel - charges_reelles, 2)
    resultat_budget = round(ca_budget - charges_budget, 2)

    return {
        "CA réel": fmt_eur(ca_reel),
        "CA budget": fmt_eur(ca_budget),
        "Écart CA": fmt_pct((ca_reel - ca_budget) / ca_budget) if ca_budget else "N/D",
        "Résultat réel": fmt_eur(resultat_reel),
        "Résultat budget": fmt_eur(resultat_budget),
        "Marge nette": fmt_pct(marge_nette(resultat_reel, ca_reel)) if ca_reel else "N/D",
        "Trésorerie": fmt_eur(tresorerie),
        "Effectif": str(effectif),
        "CA/salarié": fmt_eur(ca_reel / effectif) if effectif else "N/D",
    }
