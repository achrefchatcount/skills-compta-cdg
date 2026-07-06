"""
Gestion RH française — masse salariale, effectifs, turnover, plan de formation.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import pandas as pd

CategoriePoste = Literal["cadre", "etam", "ouvrier", "direction", "apprenti"]


@dataclass
class Employe:
    """Représente un employé dans le suivi RH."""
    matricule: str
    nom: str
    categorie: CategoriePoste
    salaire_brut_mensuel: float
    date_entree: str    # YYYY-MM-DD
    date_sortie: str | None = None  # None = toujours présent
    temps_partiel: float = 1.0      # 1.0 = temps plein, 0.5 = mi-temps


def masse_salariale(
    effectifs: list[Employe],
    nb_mois: int = 12,
) -> dict[str, float | int]:
    """
    Calcule la masse salariale annuelle par catégorie.

    Args:
        effectifs: Liste des employés actifs.
        nb_mois: Nombre de mois (12 par défaut, 13 si 13e mois).

    Returns:
        Dict avec total_brut_annuel, nb_employes, detail_par_categorie.
    """
    from .paie import calculer_bulletin

    total_brut = 0.0
    total_charges_pat = 0.0
    detail: dict[str, dict[str, float | int]] = {}

    for emp in effectifs:
        salaire_effectif = emp.salaire_brut_mensuel * emp.temps_partiel
        statut = "cadre" if emp.categorie in ("cadre", "direction") else "non_cadre"
        bulletin = calculer_bulletin(salaire_effectif, statut)

        brut_annuel = salaire_effectif * nb_mois
        charges_annuelles = bulletin["total_cotisations_patronales"] * nb_mois
        total_brut += brut_annuel
        total_charges_pat += charges_annuelles

        cat = emp.categorie
        if cat not in detail:
            detail[cat] = {"nb": 0, "brut": 0.0, "charges": 0.0}
        detail[cat]["nb"] += 1
        detail[cat]["brut"] = round(detail[cat]["brut"] + brut_annuel, 2)
        detail[cat]["charges"] = round(detail[cat]["charges"] + charges_annuelles, 2)

    return {
        "nb_employes": len(effectifs),
        "total_brut_annuel": round(total_brut, 2),
        "total_charges_patronales": round(total_charges_pat, 2),
        "cout_total_annuel": round(total_brut + total_charges_pat, 2),
        "detail_par_categorie": detail,
    }


def taux_turnover(
    effectif_debut: int,
    effectif_fin: int,
    nb_departs: int,
    nb_arrivees: int,
) -> float:
    """
    Calcule le taux de turnover annuel.

    Formule : (départs + arrivées) / 2 / effectif_moyen × 100
    Norme : < 15 % satisfaisant ; > 25 % problématique.

    Returns:
        Taux en pourcentage (float entre 0 et 100+).
    """
    effectif_moyen = (effectif_debut + effectif_fin) / 2
    if effectif_moyen == 0:
        raise ValueError("L'effectif moyen ne peut pas être 0.")
    return round((nb_departs + nb_arrivees) / 2 / effectif_moyen * 100, 2)


def cout_recrutement(
    salaire_brut_mensuel: float,
    duree_recrutement_mois: float = 2.0,
    cout_formation_integration: float = 0.0,
) -> dict[str, float]:
    """
    Estime le coût total d'un recrutement.

    Inclut : coût d'opportunité du poste vacant + formation/intégration.

    Args:
        salaire_brut_mensuel: Salaire du poste.
        duree_recrutement_mois: Durée avant prise de poste effective.
        cout_formation_integration: Coût direct de formation/onboarding.

    Returns:
        Dict avec cout_vacance, cout_formation, cout_total_estime.
    """
    cout_vacance = round(salaire_brut_mensuel * duree_recrutement_mois, 2)
    return {
        "cout_vacance_poste": cout_vacance,
        "cout_formation_integration": cout_formation_integration,
        "cout_total_estime": round(cout_vacance + cout_formation_integration, 2),
    }


def absenteisme(
    nb_jours_absences: float,
    nb_jours_theoriques: float,
) -> dict[str, float | str]:
    """
    Calcule le taux d'absentéisme.

    Formule : jours_absences / jours_théoriques × 100
    Norme FR : 4–5 % (au-delà = problème à investiguer).

    Returns:
        Dict avec taux_pct, interpretation.
    """
    if nb_jours_theoriques == 0:
        raise ValueError("nb_jours_theoriques ne peut pas être 0.")
    taux = round(nb_jours_absences / nb_jours_theoriques * 100, 2)
    if taux < 3:
        interpretation = "✓ Faible absentéisme"
    elif taux < 6:
        interpretation = "⚠ Absentéisme dans la moyenne"
    else:
        interpretation = "✗ Absentéisme élevé — à investiguer"
    return {"taux_pct": taux, "interpretation": interpretation}


def plan_formation_budget(
    masse_salariale_brute: float,
    taux_obligation_legale: float = 0.011,
) -> dict[str, float]:
    """
    Calcule le budget formation légal (contribution à la formation professionnelle).

    Taux légal 2024 : 1,1 % de la masse salariale brute (entreprises ≥ 11 salariés).

    Returns:
        Dict avec contribution_legale, budget_recommande (1,5× légal).
    """
    contribution = round(masse_salariale_brute * taux_obligation_legale, 2)
    return {
        "masse_salariale_base": masse_salariale_brute,
        "taux_legal": f"{taux_obligation_legale * 100:.1f} %",
        "contribution_legale_minimale": contribution,
        "budget_recommande": round(contribution * 1.5, 2),
    }


def effectifs_vers_df(effectifs: list[Employe]) -> pd.DataFrame:
    """Convertit une liste d'employés en DataFrame."""
    return pd.DataFrame([
        {
            "matricule": e.matricule,
            "nom": e.nom,
            "categorie": e.categorie,
            "salaire_brut": e.salaire_brut_mensuel,
            "temps_partiel": e.temps_partiel,
            "date_entree": e.date_entree,
            "date_sortie": e.date_sortie or "—",
        }
        for e in effectifs
    ])
