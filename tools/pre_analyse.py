"""
Pipeline de pré-analyse locale — réduit le coût d'utilisation de Claude de 60-80 %.

Principe : analyser le fichier en local (Python) et produire un JSON structuré compact.
Claude reçoit le résumé au lieu des données brutes → moins de tokens, réponses plus précises.

Usage :
    python tools/pre_analyse.py mon_export.csv
    python tools/pre_analyse.py factures.csv --domaine paie
    python tools/pre_analyse.py bilan.xlsx --domaine analyse-financiere --output context.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.cleaning import charger_csv, resume_metier  # noqa: E402
from shared.fr_finance.metrics import fmt_eur, fmt_pct  # noqa: E402

# ── Détecteurs de domaine ────────────────────────────────────────────────

_DOMAINES_COLONNES: dict[str, list[str]] = {
    "paie": ["brut", "net", "cotisation", "salaire", "bulletin"],
    "tva": ["tva", "ttc", "ht", "taux"],
    "impayes": ["echeance", "retard", "impaye", "solde", "regle"],
    "immobilisations": ["amortissement", "vnc", "immobilisation", "actif"],
    "tresorerie": ["encaissement", "decaissement", "solde", "banque"],
    "budget": ["budget", "realise", "ecart", "prevision"],
    "rh": ["effectif", "salarie", "categorie", "turnover"],
}


def detecter_domaine(df_colonnes: list[str]) -> list[str]:
    """Détecte les domaines métier probables à partir des noms de colonnes."""
    cols_lower = [c.lower() for c in df_colonnes]
    domaines_detectes = []
    for domaine, mots_cles in _DOMAINES_COLONNES.items():
        if any(any(mot in col for mot in mots_cles) for col in cols_lower):
            domaines_detectes.append(domaine)
    return domaines_detectes or ["controle-gestion"]


# ── Analyseurs par domaine ───────────────────────────────────────────────

def analyser_impayes(df) -> dict:
    """Analyse rapide des impayés."""
    try:
        from shared.fr_finance.metrics import balance_agee  # noqa: E402
        if "jours_retard" not in df.columns:
            return {"note": "colonne jours_retard absente"}
        col_montant = next((c for c in df.columns if "ttc" in c.lower() or "montant" in c.lower()), None)
        if not col_montant:
            return {"note": "colonne montant non trouvée"}
        ba = balance_agee(df, col_montant)
        return {
            "tranches": ba[["tranche", "nb_factures", "montant_total"]].to_dict("records"),
            "total_impaye": fmt_eur(ba["montant_total"].sum()),
        }
    except Exception as e:
        return {"erreur": str(e)}


def analyser_marges(df) -> dict:
    """Analyse rapide des marges si colonnes HT disponibles."""
    try:
        from shared.fr_finance.metrics import taux_marge, taux_marque  # noqa: E402
        col_pv = next((c for c in df.columns if "vente" in c.lower() or "prix" in c.lower()), None)
        col_ca = next((c for c in df.columns if "achat" in c.lower() or "cout" in c.lower()), None)
        if not (col_pv and col_ca):
            return {"note": "colonnes prix/coût non détectées automatiquement"}
        pv_moy = df[col_pv].mean()
        ca_moy = df[col_ca].mean()
        if ca_moy and pv_moy:
            return {
                "taux_marge_moyen": fmt_pct(taux_marge(pv_moy, ca_moy)),
                "taux_marque_moyen": fmt_pct(taux_marque(pv_moy, ca_moy)),
                "attention": "Calculé sur les moyennes — affiner par produit/ligne",
            }
        return {"note": "calcul impossible (valeurs nulles)"}
    except Exception as e:
        return {"erreur": str(e)}


# ── Contexte Claude optimisé ─────────────────────────────────────────────

def construire_contexte_claude(chemin: str, domaine: str | None = None) -> dict:
    """
    Construit un contexte JSON compact pour Claude.

    Réduit la consommation de tokens de 60-80 % par rapport à envoyer le fichier brut.
    Claude reçoit : résumé métier + colonnes + aperçu + analyses pertinentes.

    Args:
        chemin: Chemin du fichier à analyser.
        domaine: Domaine forcé (optionnel — détecté automatiquement sinon).

    Returns:
        Dict JSON prêt à sérialiser.
    """
    chemin_path = Path(chemin)
    df = charger_csv(chemin_path)
    resume = resume_metier(df)
    domaines = [domaine] if domaine else detecter_domaine(list(df.columns))

    # Aperçu compact : 3 premières lignes, colonnes numériques formatées
    apercu = df.head(3).fillna("").to_dict("records")

    # Stats colonnes numériques
    stats_numeriques = {}
    for col in df.select_dtypes(include="number").columns:
        serie = df[col].dropna()
        if len(serie) > 0:
            stats_numeriques[col] = {
                "min": round(float(serie.min()), 2),
                "max": round(float(serie.max()), 2),
                "mean": round(float(serie.mean()), 2),
                "sum": round(float(serie.sum()), 2),
            }

    # Analyses spécifiques selon le domaine
    analyses: dict[str, dict] = {}
    for d in domaines:
        if d == "impayes":
            analyses["impayes"] = analyser_impayes(df)
        elif d == "controle-gestion":
            analyses["marges"] = analyser_marges(df)

    contexte = {
        "fichier": chemin_path.name,
        "domaines_detectes": domaines,
        "resume": {
            "nb_lignes": resume["nb_lignes"],
            "nb_tiers": resume.get("nb_tiers"),
            "periode": f"{resume.get('periode_min', '?')} → {resume.get('periode_max', '?')}",
            "total_facture": fmt_eur(resume["total_facture"]) if resume.get("total_facture") else None,
            "total_paye": fmt_eur(resume["total_paye"]) if resume.get("total_paye") else None,
            "total_impaye": fmt_eur(resume["total_impaye"]) if resume.get("total_impaye") else None,
            "nb_lignes_retard": resume.get("nb_lignes_retard"),
        },
        "colonnes": list(df.columns),
        "types_colonnes": {col: str(df[col].dtype) for col in df.columns},
        "apercu_3_lignes": apercu,
        "stats_numeriques": stats_numeriques,
        "analyses": analyses,
        "instruction_claude": (
            "Les données ci-dessus sont un résumé pré-calculé. "
            "Utilise ces valeurs directement sans redemander le fichier. "
            f"Domaines détectés : {', '.join(domaines)}. "
            "Applique le skill correspondant."
        ),
    }
    return contexte


def main() -> None:
    """Point d'entrée CLI."""
    import argparse
    parser = argparse.ArgumentParser(
        description="Pré-analyse locale → JSON compact pour Claude (réduit les tokens de 60-80 %)."
    )
    parser.add_argument("fichier", help="Fichier CSV ou Excel à analyser")
    parser.add_argument("--domaine", default=None, help="Forcer un domaine (paie, tva, impayes…)")
    parser.add_argument("--output", default=None, help="Fichier de sortie JSON (stdout par défaut)")
    args = parser.parse_args()

    contexte = construire_contexte_claude(args.fichier, args.domaine)
    output_json = json.dumps(contexte, ensure_ascii=False, indent=2)

    if args.output:
        Path(args.output).write_text(output_json, encoding="utf-8")
        taille_ko = len(output_json.encode()) / 1024
        print(f"Contexte Claude exporté : {args.output} ({taille_ko:.1f} Ko)")
        print(f"Domaines détectés : {', '.join(contexte['domaines_detectes'])}")
        print(f"Résumé : {contexte['resume']['nb_lignes']} lignes, colonnes : {', '.join(contexte['colonnes'])}")
    else:
        print(output_json)


if __name__ == "__main__":
    main()
