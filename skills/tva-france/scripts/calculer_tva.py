"""
CLI de calcul TVA française — résumé CA3.

Usage :
    python calculer_tva.py ventes.csv --col-ht montant_ht --col-taux taux_tva
    python calculer_tva.py ventes.csv achats.csv --col-ht montant_ht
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
from shared.fr_finance.tva import ca3_depuis_df, ca3_tva_deductible, tva_a_declarer  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Calcul TVA française — résumé CA3.")
    parser.add_argument("ventes", help="Fichier des ventes (CSV ou Excel)")
    parser.add_argument("achats", nargs="?", help="Fichier des achats (optionnel)")
    parser.add_argument("--col-ht", default="montant_ht", help="Colonne montant HT")
    parser.add_argument("--col-taux", default=None, help="Colonne taux TVA")
    args = parser.parse_args()

    print(f"Chargement ventes : {args.ventes}…")
    df_ventes = charger_csv(args.ventes)

    recap = ca3_depuis_df(df_ventes, col_ht=args.col_ht, col_taux=args.col_taux)
    tva_coll = recap["tva_collectee"].sum()

    print("\n── TVA Collectée (ventes) ──────────────────────")
    for _, row in recap.iterrows():
        print(f"  Taux {row['taux_pct']:>8s} | Base HT : {fmt_eur(row['base_ht']):>15s} | TVA : {fmt_eur(row['tva_collectee']):>12s}")
    print(f"  {'TOTAL':>29s} | TVA : {fmt_eur(tva_coll):>12s}")

    tva_ded = 0.0
    if args.achats:
        print(f"\nChargement achats : {args.achats}…")
        df_achats = charger_csv(args.achats)
        tva_ded = ca3_tva_deductible(df_achats, col_ht=args.col_ht, col_taux=args.col_taux)
        print("\n── TVA Déductible (achats) ─────────────────────")
        print(f"  Total TVA déductible : {fmt_eur(tva_ded)}")

    result = tva_a_declarer(tva_coll, tva_ded)
    print("\n── Solde CA3 ───────────────────────────────────")
    print(f"  TVA collectée   : {fmt_eur(result['tva_collectee'])}")
    print(f"  TVA déductible  : {fmt_eur(result['tva_deductible'])}")
    print(f"  TVA nette       : {fmt_eur(result['tva_nette'])}")
    print(f"  → {result['type'].upper()}")


if __name__ == "__main__":
    main()
