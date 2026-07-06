"""CLI de calcul de paie française."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.metrics import fmt_eur, fmt_pct  # noqa: E402
from shared.fr_finance.paie import (  # noqa: E402
    PMSS_2024,
    SMIC_MENSUEL_2024,
    calculer_bulletin,
    charge_totale_annuelle,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Calcul bulletin de paie France 2024.")
    parser.add_argument("brut", type=float, help="Salaire brut mensuel")
    parser.add_argument("--statut", choices=["cadre", "non_cadre"], default="non_cadre")
    parser.add_argument("--annuel", action="store_true", help="Afficher le coût annuel")
    args = parser.parse_args()

    res = calculer_bulletin(args.brut, args.statut)
    print(f"\n── Bulletin de paie (brut : {fmt_eur(args.brut)}, {args.statut}) ──────────────")
    print(f"  Plafond SS mensuel (PMSS) : {fmt_eur(PMSS_2024)}")
    print(f"  SMIC mensuel             : {fmt_eur(SMIC_MENSUEL_2024)}")
    print("\n  Cotisations salariales :")
    for k, v in res["cotisations_salariales"].items():
        print(f"    {k:<30s} : {fmt_eur(v):>12s}")
    print("  ─────────────────────────────────────────────────")
    print(f"  Total cotisations sal.   : {fmt_eur(res['total_cotisations_salariales']):>12s}")
    print(f"  NET AVANT IMPÔT          : {fmt_eur(res['net_avant_impot']):>12s}")
    print(f"  Ratio net/brut           : {fmt_pct(res['net_avant_impot']/args.brut):>12s}")
    print("\n  Cotisations patronales :")
    for k, v in res["cotisations_patronales"].items():
        print(f"    {k:<30s} : {fmt_eur(v):>12s}")
    print("  ─────────────────────────────────────────────────")
    print(f"  Total cotisations pat.   : {fmt_eur(res['total_cotisations_patronales']):>12s}")
    print(f"  COÛT EMPLOYEUR           : {fmt_eur(res['cout_employeur']):>12s}")

    if args.annuel:
        ann = charge_totale_annuelle(args.brut, args.statut)
        print("\n── Coût annuel ───────────────────────────────────────────────────────")
        print(f"  Brut annuel              : {fmt_eur(ann['brut_annuel']):>12s}")
        print(f"  Charges patronales       : {fmt_eur(ann['charges_patronales_annuelles']):>12s}")
        print(f"  COÛT TOTAL ANNUEL        : {fmt_eur(ann['cout_total_annuel']):>12s}")


if __name__ == "__main__":
    main()
