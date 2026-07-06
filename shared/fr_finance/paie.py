"""
Calcul de la paie française 2024.

Cotisations sociales : taux officiels URSSAF 2024.
Ne constitue pas un bulletin de paie officiel — à valider par un expert-comptable.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

StatutSalarie = Literal["cadre", "non_cadre"]

# ── Taux de cotisations URSSAF 2024 ─────────────────────────────────────
# Format : (taux_salarial, taux_patronal) en décimal

COTISATIONS_2024: dict[str, tuple[float, float]] = {
    # Sécurité sociale maladie
    "maladie_patronale": (0.0, 0.1310),
    # Vieillesse plafonnée (dans le plafond sécu)
    "vieillesse_plafonnee_sal": (0.0690, 0.0855),
    # Vieillesse déplafonnée
    "vieillesse_deplafonnee_sal": (0.0040, 0.0175),
    # Allocations familiales
    "allocations_familiales": (0.0, 0.0345),
    # Chômage
    "chomage_patronal": (0.0, 0.0405),
    # Accidents du travail (taux moyen indicatif)
    "accidents_travail": (0.0, 0.0230),
    # CSG déductible
    "csg_deductible": (0.0675, 0.0),
    # CSG non déductible
    "csg_non_deductible": (0.0290, 0.0),
    # CRDS
    "crds": (0.0050, 0.0),
}

# Plafond mensuel de la Sécurité Sociale 2024
PMSS_2024 = 3_864.0

# SMIC mensuel brut 2024 (base 35h)
SMIC_MENSUEL_2024 = 1_766.92


@dataclass
class BulletinPaie:
    """Résumé d'un calcul de bulletin de paie."""
    salaire_brut: float
    statut: StatutSalarie
    # Calculés
    cotisations_salariales: dict[str, float] = field(default_factory=dict)
    cotisations_patronales: dict[str, float] = field(default_factory=dict)
    net_avant_impot: float = 0.0
    cout_employeur: float = 0.0
    taux_prelevement_source: float = 0.0  # à renseigner manuellement
    net_apres_impot: float = 0.0

    def __post_init__(self) -> None:
        result = calculer_bulletin(self.salaire_brut, self.statut)
        self.cotisations_salariales = result["cotisations_salariales"]
        self.cotisations_patronales = result["cotisations_patronales"]
        self.net_avant_impot = result["net_avant_impot"]
        self.cout_employeur = result["cout_employeur"]
        self.net_apres_impot = round(
            self.net_avant_impot * (1 - self.taux_prelevement_source), 2
        )


def calculer_bulletin(
    salaire_brut: float,
    statut: StatutSalarie = "non_cadre",
) -> dict[str, float | dict[str, float]]:
    """
    Calcule les cotisations sociales et le net à payer.

    Taux URSSAF 2024 (indicatifs — peuvent varier selon convention collective et AT).

    Args:
        salaire_brut: Salaire brut mensuel en euros.
        statut: 'cadre' ou 'non_cadre'.

    Returns:
        Dict avec cotisations_salariales, cotisations_patronales,
        total_sal, total_pat, net_avant_impot, cout_employeur.
    """
    if salaire_brut < 0:
        raise ValueError("Le salaire brut ne peut pas être négatif.")

    part_plafonnee = min(salaire_brut, PMSS_2024)
    base_csg = salaire_brut * 0.9825  # abattement 1,75 % pour frais pro

    cotisations_sal: dict[str, float] = {
        "vieillesse_plafonnee": round(part_plafonnee * COTISATIONS_2024["vieillesse_plafonnee_sal"][0], 2),
        "vieillesse_deplafonnee": round(salaire_brut * COTISATIONS_2024["vieillesse_deplafonnee_sal"][0], 2),
        "csg_deductible": round(base_csg * COTISATIONS_2024["csg_deductible"][0], 2),
        "csg_non_deductible": round(base_csg * COTISATIONS_2024["csg_non_deductible"][0], 2),
        "crds": round(base_csg * COTISATIONS_2024["crds"][0], 2),
    }
    # Retraite complémentaire AGIRC-ARRCO (tranche 1 dans le PMSS)
    if statut == "cadre":
        cotisations_sal["agirc_arrco_t1"] = round(part_plafonnee * 0.0315, 2)
        cotisations_sal["agirc_arrco_t2"] = round(max(0, salaire_brut - PMSS_2024) * 0.0864, 2)
        cotisations_sal["apec"] = round(min(salaire_brut, 4 * PMSS_2024) * 0.00024, 2)
    else:
        cotisations_sal["arrco_t1"] = round(part_plafonnee * 0.0315, 2)

    cotisations_pat: dict[str, float] = {
        "maladie": round(salaire_brut * COTISATIONS_2024["maladie_patronale"][1], 2),
        "vieillesse_plafonnee": round(part_plafonnee * COTISATIONS_2024["vieillesse_plafonnee_sal"][1], 2),
        "vieillesse_deplafonnee": round(salaire_brut * COTISATIONS_2024["vieillesse_deplafonnee_sal"][1], 2),
        "allocations_familiales": round(salaire_brut * COTISATIONS_2024["allocations_familiales"][1], 2),
        "chomage": round(salaire_brut * COTISATIONS_2024["chomage_patronal"][1], 2),
        "accidents_travail": round(salaire_brut * COTISATIONS_2024["accidents_travail"][1], 2),
    }
    if statut == "cadre":
        cotisations_pat["agirc_arrco_t1"] = round(part_plafonnee * 0.0473, 2)
        cotisations_pat["agirc_arrco_t2"] = round(max(0, salaire_brut - PMSS_2024) * 0.1296, 2)
        cotisations_pat["apec"] = round(min(salaire_brut, 4 * PMSS_2024) * 0.00036, 2)
    else:
        cotisations_pat["arrco_t1"] = round(part_plafonnee * 0.0473, 2)

    total_sal = round(sum(cotisations_sal.values()), 2)
    total_pat = round(sum(cotisations_pat.values()), 2)
    net_avant_impot = round(salaire_brut - total_sal, 2)
    cout_employeur = round(salaire_brut + total_pat, 2)

    return {
        "salaire_brut": salaire_brut,
        "cotisations_salariales": cotisations_sal,
        "cotisations_patronales": cotisations_pat,
        "total_cotisations_salariales": total_sal,
        "total_cotisations_patronales": total_pat,
        "net_avant_impot": net_avant_impot,
        "cout_employeur": cout_employeur,
    }


def conges_payes(
    salaire_brut_mensuel: float,
    nb_jours_cp: int,
    nb_jours_travailles_ref: int = 26,
) -> float:
    """
    Calcule l'indemnité de congés payés (méthode du 1/10).

    Formule réglementaire FR : max(maintien salaire, 1/10 de la masse salariale des 12 derniers mois).
    Ici : approximation par la méthode du maintien (salaire journalier × nb jours).

    Args:
        salaire_brut_mensuel: Salaire mensuel de référence.
        nb_jours_cp: Nombre de jours de CP pris.
        nb_jours_travailles_ref: Jours travaillés dans le mois de référence (défaut 26 j ouvrables).

    Returns:
        Indemnité CP brute.
    """
    if nb_jours_travailles_ref <= 0:
        raise ValueError("Le nombre de jours travaillés de référence doit être > 0.")
    salaire_journalier = salaire_brut_mensuel / nb_jours_travailles_ref
    return round(salaire_journalier * nb_jours_cp, 2)


def charge_totale_annuelle(salaire_brut_mensuel: float, statut: StatutSalarie = "non_cadre", nb_mois: int = 12) -> dict[str, float]:
    """
    Calcule le coût employeur annuel total (charges comprises).

    Args:
        salaire_brut_mensuel: Salaire mensuel brut.
        statut: Statut du salarié.
        nb_mois: Nombre de mois (13 si 13e mois, etc.).

    Returns:
        Dict avec brut_annuel, charges_patronales_annuelles, cout_total_annuel.
    """
    bulletin = calculer_bulletin(salaire_brut_mensuel, statut)
    brut_annuel = round(salaire_brut_mensuel * nb_mois, 2)
    charges_pat_annuelles = round(bulletin["total_cotisations_patronales"] * nb_mois, 2)
    return {
        "brut_annuel": brut_annuel,
        "charges_patronales_annuelles": charges_pat_annuelles,
        "cout_total_annuel": round(brut_annuel + charges_pat_annuelles, 2),
        "net_annuel_avant_impot": round(bulletin["net_avant_impot"] * nb_mois, 2),
    }
