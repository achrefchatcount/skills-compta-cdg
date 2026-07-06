"""
Analyse financière — ratios de liquidité, solvabilité, rentabilité et activité.

Ratios standards PCG / Banque de France.
"""
from __future__ import annotations

from typing import Literal

TypeRatio = Literal["liquidite", "solvabilite", "rentabilite", "activite"]


# ── Ratios de liquidité ──────────────────────────────────────────────────

def ratio_liquidite_courante(actif_circulant: float, dettes_court_terme: float) -> float:
    """
    Ratio de liquidité courante.

    Formule : actif_circulant / dettes_court_terme
    Norme : > 1 (idéalement > 1,5)
    Risque si < 1 : l'entreprise ne peut pas couvrir ses dettes CT avec ses actifs CT.
    """
    if dettes_court_terme == 0:
        raise ValueError("dettes_court_terme ne peut pas être 0.")
    return round(actif_circulant / dettes_court_terme, 4)


def ratio_liquidite_rapide(
    actif_circulant: float,
    stocks: float,
    dettes_court_terme: float,
) -> float:
    """
    Ratio de liquidité rapide (quick ratio).

    Formule : (actif_circulant − stocks) / dettes_court_terme
    Norme : > 1
    """
    if dettes_court_terme == 0:
        raise ValueError("dettes_court_terme ne peut pas être 0.")
    return round((actif_circulant - stocks) / dettes_court_terme, 4)


def ratio_liquidite_immediate(disponibilites: float, dettes_court_terme: float) -> float:
    """
    Ratio de liquidité immédiate (cash ratio).

    Formule : disponibilités / dettes_court_terme
    Norme : > 0,2
    """
    if dettes_court_terme == 0:
        raise ValueError("dettes_court_terme ne peut pas être 0.")
    return round(disponibilites / dettes_court_terme, 4)


# ── Ratios de solvabilité ────────────────────────────────────────────────

def ratio_autonomie_financiere(capitaux_propres: float, total_passif: float) -> float:
    """
    Ratio d'autonomie financière.

    Formule : capitaux_propres / total_passif
    Norme : > 0,3 (30 % du bilan en fonds propres)
    """
    if total_passif == 0:
        raise ValueError("total_passif ne peut pas être 0.")
    return round(capitaux_propres / total_passif, 4)


def ratio_endettement(dettes_financieres: float, capitaux_propres: float) -> float:
    """
    Ratio d'endettement (gearing).

    Formule : dettes_financières / capitaux_propres
    Norme : < 1 (100 %)
    Risque si > 1 : la dette dépasse les fonds propres.
    """
    if capitaux_propres == 0:
        raise ValueError("capitaux_propres ne peut pas être 0.")
    return round(dettes_financieres / capitaux_propres, 4)


def capacite_remboursement(dettes_financieres: float, caf: float) -> float:
    """
    Capacité de remboursement (en années).

    Formule : dettes_financières / CAF
    Norme : < 3 ans (banques acceptent jusqu'à 5 ans)
    """
    if caf == 0:
        raise ValueError("CAF ne peut pas être 0.")
    return round(dettes_financieres / caf, 2)


# ── Ratios de rentabilité ────────────────────────────────────────────────

def roe(resultat_net: float, capitaux_propres: float) -> float:
    """
    Return On Equity — rentabilité des capitaux propres.

    Formule : résultat_net / capitaux_propres
    """
    if capitaux_propres == 0:
        raise ValueError("capitaux_propres ne peut pas être 0.")
    return round(resultat_net / capitaux_propres, 4)


def roa(resultat_net: float, total_actif: float) -> float:
    """
    Return On Assets — rentabilité de l'actif total.

    Formule : résultat_net / total_actif
    """
    if total_actif == 0:
        raise ValueError("total_actif ne peut pas être 0.")
    return round(resultat_net / total_actif, 4)


def roce(
    ebit: float,
    capitaux_propres: float,
    dettes_financieres_nettes: float,
) -> float:
    """
    Return On Capital Employed — rentabilité du capital employé.

    Formule : EBIT / (capitaux_propres + dettes_financières_nettes)
    """
    capital_employe = capitaux_propres + dettes_financieres_nettes
    if capital_employe == 0:
        raise ValueError("Le capital employé ne peut pas être 0.")
    return round(ebit / capital_employe, 4)


def marge_nette(resultat_net: float, chiffre_affaires: float) -> float:
    """
    Marge nette.

    Formule : résultat_net / CA
    """
    if chiffre_affaires == 0:
        raise ValueError("chiffre_affaires ne peut pas être 0.")
    return round(resultat_net / chiffre_affaires, 4)


def marge_ebitda(ebitda: float, chiffre_affaires: float) -> float:
    """
    Marge EBITDA (≈ EBE / CA).

    Formule : EBITDA / CA
    Norme sectorielle variable (> 15 % en général satisfaisant).
    """
    if chiffre_affaires == 0:
        raise ValueError("chiffre_affaires ne peut pas être 0.")
    return round(ebitda / chiffre_affaires, 4)


# ── Ratios d'activité ────────────────────────────────────────────────────

def rotation_stocks(
    cout_ventes: float,
    stock_moyen: float,
) -> float:
    """
    Rotation des stocks (en fois par an).

    Formule : coût des ventes / stock moyen
    Plus c'est élevé, mieux c'est (stocks écoulés rapidement).
    """
    if stock_moyen == 0:
        raise ValueError("stock_moyen ne peut pas être 0.")
    return round(cout_ventes / stock_moyen, 2)


def delai_rotation_stocks(cout_ventes: float, stock_moyen: float) -> float:
    """
    Délai de rotation des stocks (en jours).

    Formule : (stock_moyen / coût_ventes) × 365
    """
    if cout_ventes == 0:
        raise ValueError("cout_ventes ne peut pas être 0.")
    return round((stock_moyen / cout_ventes) * 365, 1)


def delai_paiement_clients(creances_clients: float, ca_ttc: float) -> float:
    """
    Délai moyen de paiement clients (en jours) — identique au DSO.

    Formule : (créances clients / CA TTC) × 365
    """
    if ca_ttc == 0:
        raise ValueError("ca_ttc ne peut pas être 0.")
    return round((creances_clients / ca_ttc) * 365, 1)


def delai_paiement_fournisseurs(dettes_fournisseurs: float, achats_ttc: float) -> float:
    """
    Délai moyen de paiement fournisseurs (en jours).

    Formule : (dettes fournisseurs / achats TTC) × 365
    Norme légale FR : 60 jours date de facture (ou 45 jours fin de mois).
    """
    if achats_ttc == 0:
        raise ValueError("achats_ttc ne peut pas être 0.")
    return round((dettes_fournisseurs / achats_ttc) * 365, 1)


# ── Synthèse et interprétation ───────────────────────────────────────────

def interprete_ratio(nom: str, valeur: float) -> str:
    """
    Retourne une interprétation textuelle d'un ratio selon les normes usuelles.
    """
    normes = {
        "liquidite_courante": [(1.5, "✓ Bonne liquidité"), (1.0, "⚠ Liquidité limite"), (0, "✗ Risque de liquidité")],
        "autonomie_financiere": [(0.5, "✓ Très autonome"), (0.3, "⚠ Autonomie correcte"), (0, "✗ Fort endettement")],
        "endettement": [(0.5, "✓ Faible endettement"), (1.0, "⚠ Endettement modéré"), (float("inf"), "✗ Surendetté")],
        "roe": [(0.15, "✓ Rentabilité élevée"), (0.08, "⚠ Rentabilité correcte"), (0, "✗ Rentabilité faible")],
    }
    if nom not in normes:
        return f"Ratio {nom} : {valeur:.4f}"
    for seuil, label in sorted(normes[nom], key=lambda x: -x[0]):
        if valeur >= seuil:
            return f"{label} ({valeur:.2%})"
    return f"Ratio {nom} : {valeur:.4f}"


def tableau_ratios(
    bilan: dict[str, float],
    compte_resultat: dict[str, float],
) -> list[dict[str, str | float]]:
    """
    Calcule tous les ratios disponibles depuis un bilan et un compte de résultat.

    Clés attendues dans bilan :
        actif_circulant, stocks, disponibilites, dettes_court_terme,
        capitaux_propres, total_actif, total_passif, dettes_financieres,
        dettes_fournisseurs, creances_clients

    Clés attendues dans compte_resultat :
        chiffre_affaires, resultat_net, ebit, ebitda, caf, achats_ttc, cout_ventes

    Les clés manquantes sont ignorées (le ratio n'est pas calculé).

    Returns:
        Liste de dicts {nom, valeur, interpretation}.
    """
    ratios: list[dict[str, str | float]] = []

    def _add(nom: str, fn, *args) -> None:
        try:
            v = fn(*args)
            ratios.append({"nom": nom, "valeur": v, "interpretation": interprete_ratio(nom, v)})
        except (ValueError, KeyError, ZeroDivisionError):
            pass

    b, cr = bilan, compte_resultat
    _add("liquidite_courante", ratio_liquidite_courante, b.get("actif_circulant", 0), b.get("dettes_court_terme", 0))
    _add("liquidite_rapide", ratio_liquidite_rapide, b.get("actif_circulant", 0), b.get("stocks", 0), b.get("dettes_court_terme", 0))
    _add("autonomie_financiere", ratio_autonomie_financiere, b.get("capitaux_propres", 0), b.get("total_passif", 0))
    _add("endettement", ratio_endettement, b.get("dettes_financieres", 0), b.get("capitaux_propres", 1))
    _add("roe", roe, cr.get("resultat_net", 0), b.get("capitaux_propres", 0))
    _add("roa", roa, cr.get("resultat_net", 0), b.get("total_actif", 0))
    _add("marge_nette", marge_nette, cr.get("resultat_net", 0), cr.get("chiffre_affaires", 0))
    _add("marge_ebitda", marge_ebitda, cr.get("ebitda", 0), cr.get("chiffre_affaires", 0))
    _add("rotation_stocks", rotation_stocks, cr.get("cout_ventes", 0), b.get("stocks", 0))
    _add("delai_clients", delai_paiement_clients, b.get("creances_clients", 0), cr.get("chiffre_affaires", 0))
    _add("delai_fournisseurs", delai_paiement_fournisseurs, b.get("dettes_fournisseurs", 0), cr.get("achats_ttc", 0))
    return ratios
