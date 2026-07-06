"""
CLI de calcul d'amortissements et tableau des immobilisations.

Usage :
    python amortissements.py --valeur 10000 --duree 5 --methode degressif
    python amortissements.py immobilisations.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.immobilisations import (  # noqa: E402
    Immobilisation,
)
from shared.fr_finance.metrics import fmt_eur  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Tableau d'amortissement.")
    parser.add_argument("--valeur", type=float, help="Valeur d'origine")
    parser.add_argument("--duree", type=int, help="Durée en années")
    parser.add_argument("--methode", choices=["lineaire", "degressif"], default="lineaire")
    parser.add_argument("--libelle", default="Immobilisation", help="Libellé")
    args = parser.parse_args()

    if not args.valeur or not args.duree:
        parser.print_help()
        sys.exit(1)

    immo = Immobilisation(args.libelle, args.valeur, "2024-01-01", args.duree, args.methode)
    print(f"\n── Tableau d'amortissement : {immo.libelle} ──────────────")
    print(f"  Valeur d'origine : {fmt_eur(immo.valeur_origine)}")
    print(f"  Durée : {immo.duree_ans} ans | Méthode : {immo.methode}")
    print(f"  {'Année':>5s} | {'Valeur début':>14s} | {'Dotation':>12s} | {'VNC fin':>12s} | {'Cumul':>12s}")
    print("  " + "-" * 65)
    for ligne in immo.tableau:
        print(
            f"  {ligne.annee:>5d} | {fmt_eur(ligne.valeur_debut):>14s} | "
            f"{fmt_eur(ligne.dotation):>12s} | {fmt_eur(ligne.valeur_fin):>12s} | "
            f"{fmt_eur(ligne.cumul_amort):>12s}"
        )


if __name__ == "__main__":
    main()
