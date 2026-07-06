"""
CLI de plan de trésorerie.

Usage :
    python plan_tresorerie.py mouvements.csv --solde-initial 10000
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.cleaning import charger_csv  # noqa: E402
from shared.fr_finance.metrics import fmt_eur  # noqa: E402
from shared.fr_finance.tresorerie import alertes_tresorerie  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Plan de trésorerie prévisionnel.")
    parser.add_argument("fichier", help="CSV avec colonnes mois, nature, montant")
    parser.add_argument("--solde-initial", type=float, default=0.0)
    args = parser.parse_args()

    df = charger_csv(args.fichier)
    print(f"  {len(df)} mouvements chargés.")

    # Calcul manuel si plan_tresorerie non dispo
    if "nature" in df.columns and "montant" in df.columns and "mois" in df.columns:
        pivot = df.pivot_table(values="montant", index="mois", columns="nature", aggfunc="sum", fill_value=0).reset_index()
        for col in ["encaissement", "decaissement"]:
            if col not in pivot.columns:
                pivot[col] = 0.0
        pivot = pivot.sort_values("mois").reset_index(drop=True)
        pivot["net"] = pivot["encaissement"] - pivot["decaissement"]
        pivot["solde"] = args.solde_initial + pivot["net"].cumsum()

        print(f"\n── Plan de trésorerie (solde initial : {fmt_eur(args.solde_initial)}) ──")
        print(f"  {'Mois':>8s} | {'Encaiss.':>12s} | {'Décaiss.':>12s} | {'Net':>12s} | {'Solde':>12s}")
        print("  " + "-" * 65)
        for _, row in pivot.iterrows():
            print(
                f"  {str(row['mois']):>8s} | {fmt_eur(row['encaissement']):>12s} | "
                f"{fmt_eur(row['decaissement']):>12s} | {fmt_eur(row['net']):>12s} | "
                f"{fmt_eur(row['solde']):>12s}"
            )

        alertes = alertes_tresorerie(pivot["solde"].tolist())
        for a in alertes:
            print(f"\n  ⚠ {a}")


if __name__ == "__main__":
    main()
