"""
Délais légaux et compliance française — LME, CGV, seuils réglementaires.

Références :
  - Loi LME (2008-776) : délais de paiement interentreprises
  - Code de commerce art. L.441-10 à L.441-16
  - Décret seuils de contrôle des concentrations (ADLC)
"""
from __future__ import annotations

import datetime
from dataclasses import dataclass
from typing import Literal

# ── Délais légaux de paiement (art. L.441-10 C. com.) ───────────────────

DELAI_MAX_STANDARD_JOURS = 60       # 60 jours date de facture
DELAI_MAX_FIN_DE_MOIS_JOURS = 45    # 45 jours fin de mois (option conventionnelle)
DELAI_MAX_SECTEUR_ALIMENTAIRE = 30  # 30 jours pour denrées alimentaires

# Taux de pénalités de retard légal (art. L.441-10) — 2024
# = 3 × taux d'intérêt légal (en pratique souvent 3 × ~5% = ~15%)
# Plancher légal : 40 € d'indemnité forfaitaire de recouvrement
INDEMNITE_FORFAITAIRE_RECOUVREMENT = 40.0
TAUX_PENALITE_MIN = 3 * 0.055  # 3× taux légal approximatif 2024

# ── Seuils sociaux ───────────────────────────────────────────────────────

SEUILS_SOCIAUX: dict[str, dict[str, int]] = {
    "11_salaries": {
        "seuil": 11,
        "obligations": "DUERP, affichage obligatoire, élections CSE, formation pro 1,1%",
    },
    "20_salaries": {
        "seuil": 20,
        "obligations": "Négociation NAO, participation si bénéfices, DOETH",
    },
    "50_salaries": {
        "seuil": 50,
        "obligations": "CSE obligatoire, règlement intérieur, bilan social, base de données économiques",
    },
    "250_salaries": {
        "seuil": 250,
        "obligations": "PME → ETI, seuils de publication des comptes, rapport RSE",
    },
    "300_salaries": {
        "seuil": 300,
        "obligations": "Plan de sauvegarde emploi (PSE) si licenciements collectifs",
    },
}

# ── Seuils comptables (clôture + publication) ────────────────────────────

SEUILS_COMMISSAIRE_AUX_COMPTES = {
    "SAS_SA": {
        "bilan_ou": 4_000_000,
        "ca_ou": 8_000_000,
        "salaries_ou": 50,
        "note": "Commissaire aux comptes obligatoire si 2 des 3 critères dépassés (ord. 2023)",
    }
}

CATEGORIES_ENTREPRISES = {
    "micro": {"ca_max": 900_000, "bilan_max": 450_000, "salaries_max": 10},
    "petite": {"ca_max": 18_000_000, "bilan_max": 9_000_000, "salaries_max": 50},
    "moyenne": {"ca_max": 36_000_000, "bilan_max": 18_000_000, "salaries_max": 250},
    "grande": {"ca_max": None, "bilan_max": None, "salaries_max": None},
}


@dataclass
class AlerteDelaiPaiement:
    """Résultat d'une vérification de délai de paiement."""
    reference: str
    date_facture: str
    date_echeance: str
    date_paiement: str | None
    delai_contractuel_jours: int
    retard_jours: int
    en_retard: bool
    penalites_dues: float
    indemnite_recouvrement: float
    conforme_lme: bool
    message: str


def verifier_delai_paiement(
    date_facture: str,
    date_echeance: str,
    date_paiement: str | None = None,
    reference: str = "",
    montant_ht: float = 0.0,
    secteur: Literal["standard", "alimentaire"] = "standard",
) -> AlerteDelaiPaiement:
    """
    Vérifie la conformité d'un délai de paiement avec la loi LME.

    Args:
        date_facture: Date d'émission (YYYY-MM-DD).
        date_echeance: Date d'échéance convenue (YYYY-MM-DD).
        date_paiement: Date de paiement effectif (None = non payé).
        reference: Numéro de facture.
        montant_ht: Montant HT pour calcul des pénalités.
        secteur: 'standard' (60 j) ou 'alimentaire' (30 j).

    Returns:
        AlerteDelaiPaiement avec tous les détails.
    """
    d_facture = datetime.date.fromisoformat(date_facture)
    d_echeance = datetime.date.fromisoformat(date_echeance)
    delai_contractuel = (d_echeance - d_facture).days

    delai_max = DELAI_MAX_SECTEUR_ALIMENTAIRE if secteur == "alimentaire" else DELAI_MAX_STANDARD_JOURS
    conforme_lme = delai_contractuel <= delai_max

    aujourd_hui = datetime.date.today()
    if date_paiement:
        d_paiement = datetime.date.fromisoformat(date_paiement)
        retard = max(0, (d_paiement - d_echeance).days)
    else:
        retard = max(0, (aujourd_hui - d_echeance).days)

    en_retard = retard > 0
    penalites = round(montant_ht * TAUX_PENALITE_MIN * retard / 365, 2) if en_retard and montant_ht else 0.0
    indemnite = INDEMNITE_FORFAITAIRE_RECOUVREMENT if en_retard else 0.0

    if not conforme_lme:
        message = f"NON CONFORME LME : délai contractuel {delai_contractuel} j > {delai_max} j max"
    elif en_retard:
        message = f"RETARD : {retard} jour(s) — pénalités estimées {penalites:.2f} € + indemnité {indemnite:.0f} €"
    else:
        message = f"Conforme — délai {delai_contractuel} j / {delai_max} j max"

    return AlerteDelaiPaiement(
        reference=reference,
        date_facture=date_facture,
        date_echeance=date_echeance,
        date_paiement=date_paiement or "—",
        delai_contractuel_jours=delai_contractuel,
        retard_jours=retard,
        en_retard=en_retard,
        penalites_dues=penalites,
        indemnite_recouvrement=indemnite,
        conforme_lme=conforme_lme,
        message=message,
    )


def penalites_retard(
    montant_ht: float,
    nb_jours_retard: int,
    taux_annuel: float = TAUX_PENALITE_MIN,
) -> dict[str, float]:
    """
    Calcule les pénalités de retard et l'indemnité forfaitaire.

    Args:
        montant_ht: Montant HT impayé.
        nb_jours_retard: Nombre de jours de retard.
        taux_annuel: Taux annuel (défaut : 3 × taux légal 2024).

    Returns:
        Dict avec penalites, indemnite_forfaitaire, total_du.
    """
    if nb_jours_retard <= 0:
        return {"penalites": 0.0, "indemnite_forfaitaire": 0.0, "total_du": 0.0}
    penalites = round(montant_ht * taux_annuel * nb_jours_retard / 365, 2)
    return {
        "penalites": penalites,
        "indemnite_forfaitaire": INDEMNITE_FORFAITAIRE_RECOUVREMENT,
        "total_du": round(penalites + INDEMNITE_FORFAITAIRE_RECOUVREMENT, 2),
    }


def categorie_entreprise(
    ca: float,
    bilan: float,
    nb_salaries: int,
) -> str:
    """
    Détermine la catégorie légale de l'entreprise (ordonnance 2008-1278).

    Critères : 2 des 3 dépassés → catégorie supérieure.

    Returns:
        'micro', 'petite', 'moyenne' ou 'grande'
    """
    for cat, seuils in [
        ("micro", CATEGORIES_ENTREPRISES["micro"]),
        ("petite", CATEGORIES_ENTREPRISES["petite"]),
        ("moyenne", CATEGORIES_ENTREPRISES["moyenne"]),
    ]:
        nb_criteres_ok = sum([
            ca <= (seuils["ca_max"] or float("inf")),
            bilan <= (seuils["bilan_max"] or float("inf")),
            nb_salaries <= (seuils["salaries_max"] or float("inf")),
        ])
        if nb_criteres_ok >= 2:
            return cat
    return "grande"


def seuils_sociaux_applicables(nb_salaries: int) -> list[dict]:
    """
    Retourne les obligations légales activées par l'effectif actuel.

    Args:
        nb_salaries: Effectif ETP actuel.

    Returns:
        Liste des seuils franchis avec leurs obligations.
    """
    result = []
    for nom, info in SEUILS_SOCIAUX.items():
        if nb_salaries >= info["seuil"]:
            result.append({
                "seuil": info["seuil"],
                "nom": nom,
                "obligations": info["obligations"],
                "franchi": True,
            })
    # Prochain seuil
    prochains = [info["seuil"] for info in SEUILS_SOCIAUX.values() if info["seuil"] > nb_salaries]
    if prochains:
        prochain = min(prochains)
        result.append({
            "seuil": prochain,
            "nom": "prochain",
            "obligations": f"Franchissement à {prochain} salariés — nouvelles obligations",
            "franchi": False,
        })
    return result


def audit_conformite_paiements(
    factures: list[dict],
) -> dict[str, int | float | list]:
    """
    Audite la conformité LME d'un portefeuille de factures.

    Chaque facture est un dict avec : reference, date_facture, date_echeance,
    montant_ht, date_paiement (optionnel), secteur (optionnel).

    Returns:
        Synthèse : nb_total, nb_conformes, nb_retards, nb_non_conformes_lme,
        total_penalites, alertes.
    """
    alertes = []
    nb_retards = 0
    nb_non_conformes = 0
    total_penalites = 0.0

    for f in factures:
        alerte = verifier_delai_paiement(
            date_facture=f["date_facture"],
            date_echeance=f["date_echeance"],
            date_paiement=f.get("date_paiement"),
            reference=f.get("reference", ""),
            montant_ht=f.get("montant_ht", 0.0),
            secteur=f.get("secteur", "standard"),
        )
        if not alerte.conforme_lme:
            nb_non_conformes += 1
        if alerte.en_retard:
            nb_retards += 1
            total_penalites += alerte.penalites_dues
        if not alerte.conforme_lme or alerte.en_retard:
            alertes.append({"ref": alerte.reference, "message": alerte.message})

    return {
        "nb_total": len(factures),
        "nb_conformes": len(factures) - nb_retards - nb_non_conformes,
        "nb_retards": nb_retards,
        "nb_non_conformes_lme": nb_non_conformes,
        "total_penalites_estimees": round(total_penalites, 2),
        "alertes": alertes,
    }
