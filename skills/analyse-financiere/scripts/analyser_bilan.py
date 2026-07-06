"""CLI d'analyse financière — calcul de ratios depuis un bilan et un compte de résultat."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.analyse_financiere import tableau_ratios  # noqa: E402
from shared.fr_finance.metrics import fmt_eur  # noqa: E402

_EXEMPLE_BILAN = {
    "actif_circulant": 500_000, "stocks": 150_000, "disponibilites": 80_000,
    "dettes_court_terme": 300_000, "capitaux_propres": 800_000,
    "total_actif": 1_500_000, "total_passif": 1_500_000,
    "dettes_financieres": 400_000, "creances_clients": 200_000,
    "dettes_fournisseurs": 100_000,
}
_EXEMPLE_CR = {
    "chiffre_affaires": 2_000_000, "resultat_net": 120_000,
    "ebit": 180_000, "ebitda": 250_000, "cout_ventes": 1_200_000,
    "achats_ttc": 800_000,
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calcul des ratios financiers depuis un bilan et un compte de résultat."
    )
    parser.add_argument(
        "--bilan", default=None,
        help="Fichier JSON contenant les postes du bilan (cf. --exemple pour le format)"
    )
    parser.add_argument(
        "--cr", default=None,
        help="Fichier JSON contenant les postes du compte de résultat"
    )
    parser.add_argument(
        "--exemple", action="store_true",
        help="Affiche un exemple avec des données fictives"
    )
    args = parser.parse_args()

    if args.exemple or (args.bilan is None and args.cr is None):
        bilan = _EXEMPLE_BILAN
        cr = _EXEMPLE_CR
        print("  [Mode exemple — données fictives]\n")
    else:
        bilan = json.loads(Path(args.bilan).read_text()) if args.bilan else {}
        cr = json.loads(Path(args.cr).read_text()) if args.cr else {}

    ratios = tableau_ratios(bilan, cr)
    ca = cr.get("chiffre_affaires")
    print("\n── Analyse financière ────────────────────────────────────────────────────")
    if ca:
        print(f"  Chiffre d'affaires : {fmt_eur(ca)}")
    print(f"  {len(ratios)} ratio(s) calculé(s)\n")

    categorie_courante = ""
    categories = {
        "liquidite": "Liquidité", "autonomie": "Solvabilité", "endettement": "Solvabilité",
        "capacite": "Solvabilité", "roe": "Rentabilité", "roa": "Rentabilité",
        "roce": "Rentabilité", "marge": "Rentabilité", "rotation": "Activité",
        "delai": "Activité",
    }
    for r in ratios:
        cat = next((v for k, v in categories.items() if r["nom"].startswith(k)), "Autre")
        if cat != categorie_courante:
            categorie_courante = cat
            print(f"  {cat.upper()}")
            print(f"  {'─' * 60}")
        valeur_fmt = f"{r['valeur']:.2%}" if abs(r["valeur"]) < 10 else f"{r['valeur']:.2f}×"
        print(f"  {r['nom']:<30s} {valeur_fmt:>10s}   {r['interpretation']}")
    print()


if __name__ == "__main__":
    main()
