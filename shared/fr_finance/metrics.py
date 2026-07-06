"""
Indicateurs financiers et formatage à la française.

Toutes les formules sont documentées avec leur source (PCG / usage professionnel FR).
Aucune valeur n'est inventée : si une entrée est invalide, une ValueError est levée.
"""

from __future__ import annotations

from typing import Literal

import pandas as pd

# ── Formatage français ───────────────────────────────────────────────────────

def fmt_eur(valeur: float) -> str:
    """
    Formate un float en montant EUR français.

    Exemple : fmt_eur(1234.56) → '1 234,56 €'
    Séparateur milliers = espace insécable (\\u202f), décimale = virgule.
    """
    if valeur != valeur:  # NaN
        return "N/D"
    signe = "-" if valeur < 0 else ""
    abs_val = abs(valeur)
    entier = int(abs_val)
    centimes = round((abs_val - entier) * 100)
    entier_formate = f"{entier:,}".replace(",", " ")
    return f"{signe}{entier_formate},{centimes:02d} €"


def fmt_pct(valeur: float) -> str:
    """
    Formate un ratio décimal en pourcentage français.

    Exemple : fmt_pct(0.1234) → '12,34 %'
    """
    if valeur != valeur:  # NaN
        return "N/D"
    pct = valeur * 100
    return f"{pct:.2f}".replace(".", ",") + " %"


# ── Marges (toujours en HT) ──────────────────────────────────────────────────

def marge_brute(prix_vente_ht: float, cout_achat_ht: float) -> float:
    """
    Calcule la marge brute en HT.

    Formule : marge_brute = prix_vente_ht − cout_achat_ht

    Attention : travailler toujours en HT. Ne jamais mélanger HT et TTC.
    """
    return prix_vente_ht - cout_achat_ht


def taux_marge(prix_vente_ht: float, cout_achat_ht: float) -> float:
    """
    Calcule le taux de marge (référence = coût d'achat).

    Formule : taux_marge = (prix_vente_ht − cout_achat_ht) / cout_achat_ht

    Piège classique : taux_marge ≠ taux_marque.
    Si cout_achat_ht = 0, lève ValueError.
    """
    if cout_achat_ht == 0:
        raise ValueError("cout_achat_ht ne peut pas être 0 pour calculer le taux de marge.")
    return (prix_vente_ht - cout_achat_ht) / cout_achat_ht


def taux_marque(prix_vente_ht: float, cout_achat_ht: float) -> float:
    """
    Calcule le taux de marque (référence = prix de vente).

    Formule : taux_marque = (prix_vente_ht − cout_achat_ht) / prix_vente_ht

    Piège classique : taux_marque ≠ taux_marge.
    Si prix_vente_ht = 0, lève ValueError.
    """
    if prix_vente_ht == 0:
        raise ValueError("prix_vente_ht ne peut pas être 0 pour calculer le taux de marque.")
    return (prix_vente_ht - cout_achat_ht) / prix_vente_ht


def verifier_marges(taux: float, contexte: str = "") -> list[str]:
    """
    Signale les anomalies de marges (négatif ou > 100 %).

    Retourne une liste d'avertissements (vide = RAS).
    """
    avertissements: list[str] = []
    label = f" ({contexte})" if contexte else ""
    if taux < 0:
        avertissements.append(f"ALERTE{label} : marge négative ({fmt_pct(taux)}). Vérifier le coût d'achat.")
    if taux > 1.0:
        avertissements.append(f"ALERTE{label} : marge > 100 % ({fmt_pct(taux)}). Données à contrôler.")
    return avertissements


# ── Impayés et DSO ───────────────────────────────────────────────────────────

def dso(creances_clients: float, ca_ttc: float, jours_periode: int) -> float:
    """
    Calcule le Days Sales Outstanding (délai moyen de recouvrement).

    Formule : DSO = (créances clients / CA TTC) × jours_période

    Args:
        creances_clients: Total des créances clients en cours.
        ca_ttc: Chiffre d'affaires TTC sur la période.
        jours_periode: Nombre de jours de la période (ex. 30, 90, 365).

    Returns:
        DSO en jours (float).

    Raises:
        ValueError: Si ca_ttc = 0.
    """
    if ca_ttc == 0:
        raise ValueError("ca_ttc ne peut pas être 0 pour calculer le DSO.")
    return (creances_clients / ca_ttc) * jours_periode


def balance_agee(df: pd.DataFrame, col_montant: str, col_jours_retard: str = "jours_retard") -> pd.DataFrame:
    """
    Calcule la balance âgée par tranches d'antériorité.

    Tranches : Non échu (≤0 j), 1-30 j, 31-60 j, 61-90 j, +90 j.

    Args:
        df: DataFrame contenant les lignes de créances.
        col_montant: Nom de la colonne montant.
        col_jours_retard: Nom de la colonne jours_retard (défaut = 'jours_retard').

    Returns:
        DataFrame avec colonnes : tranche, nb_factures, montant_total.
    """
    tranches = [
        ("Non échu (≤ 0 j)", (-999999, 0)),
        ("1–30 j", (1, 30)),
        ("31–60 j", (31, 60)),
        ("61–90 j", (61, 90)),
        ("+ de 90 j", (91, 999999)),
    ]
    resultats = []
    for label, (borne_min, borne_max) in tranches:
        masque = df[col_jours_retard].between(borne_min, borne_max)
        sous_df = df[masque]
        resultats.append({
            "tranche": label,
            "nb_factures": len(sous_df),
            "montant_total": sous_df[col_montant].sum(),
        })
    return pd.DataFrame(resultats)


# ── Écarts budgétaires ───────────────────────────────────────────────────────

SensNature = Literal["charge", "produit"]


def ecart_budgetaire(
    reel: float,
    budget: float,
    nature: SensNature = "charge",
) -> dict[str, float | str]:
    """
    Calcule l'écart budgétaire et son sens (favorable/défavorable).

    Formules :
        écart_valeur = réel − budget
        écart_pct    = écart_valeur / budget

    Sens :
        - Pour une CHARGE : être sous le budget est *favorable*.
        - Pour un PRODUIT/CA : être au-dessus est *favorable*.

    Args:
        reel: Valeur réalisée.
        budget: Valeur budgétée.
        nature: "charge" ou "produit".

    Returns:
        Dictionnaire avec ecart_valeur, ecart_pct, sens.

    Raises:
        ValueError: Si budget = 0.
    """
    if budget == 0:
        raise ValueError("budget ne peut pas être 0 pour calculer l'écart budgétaire.")
    ecart_val = reel - budget
    ecart_pct_val = ecart_val / budget

    if nature == "charge":
        sens = "favorable" if ecart_val < 0 else ("défavorable" if ecart_val > 0 else "neutre")
    else:  # produit / CA
        sens = "favorable" if ecart_val > 0 else ("défavorable" if ecart_val < 0 else "neutre")

    return {
        "ecart_valeur": ecart_val,
        "ecart_pct": ecart_pct_val,
        "sens": sens,
    }


# ── Soldes intermédiaires de gestion (SIG) ───────────────────────────────────

def marge_commerciale(
    ventes_marchandises: float,
    cout_achat_marchandises_vendues: float,
) -> float:
    """
    Calcule la marge commerciale (PCG).

    Formule : marge_commerciale = ventes_marchandises − coût_achat_marchandises_vendues
    """
    return ventes_marchandises - cout_achat_marchandises_vendues


def valeur_ajoutee(
    marge_comm: float,
    production: float,
    consommations_externes: float,
) -> float:
    """
    Calcule la valeur ajoutée (PCG).

    Formule : VA = marge_commerciale + production − consommations_externes
    """
    return marge_comm + production - consommations_externes


def ebe(
    va: float,
    subventions_exploitation: float,
    impots_et_taxes: float,
    charges_personnel: float,
) -> float:
    """
    Calcule l'Excédent Brut d'Exploitation (PCG).

    Formule : EBE = VA + subventions_exploitation − impôts_et_taxes − charges_personnel
    """
    return va + subventions_exploitation - impots_et_taxes - charges_personnel


def bfr(
    stocks: float,
    creances_exploitation: float,
    dettes_exploitation: float,
) -> float:
    """
    Calcule le Besoin en Fonds de Roulement (PCG).

    Formule : BFR = stocks + créances_exploitation − dettes_exploitation

    Un BFR positif est un besoin de financement ; négatif = ressource.
    """
    return stocks + creances_exploitation - dettes_exploitation


# ── Utilitaires de vérification ──────────────────────────────────────────────

def verifier_coherence_paiements(
    total_facture: float,
    total_paye: float,
    total_impaye: float,
    tolerance: float = 0.01,
) -> list[str]:
    """
    Vérifie que payé + impayé = facturé (à la tolérance d'arrondi près).

    Retourne une liste d'avertissements.
    """
    avertissements: list[str] = []
    ecart = abs(total_facture - (total_paye + total_impaye))
    if ecart > tolerance:
        avertissements.append(
            f"INCOHÉRENCE : facturé ({fmt_eur(total_facture)}) ≠ "
            f"payé ({fmt_eur(total_paye)}) + impayé ({fmt_eur(total_impaye)}). "
            f"Écart : {fmt_eur(ecart)}."
        )
    return avertissements
