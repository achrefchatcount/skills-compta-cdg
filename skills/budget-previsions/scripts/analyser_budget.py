"""CLI de suivi budgétaire — budget vs réel, alertes, rolling forecast."""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.budget import LigneBudget, analyse_budget, rolling_forecast  # noqa: E402
from shared.fr_finance.metrics import fmt_eur, fmt_pct  # noqa: E402


def _charger_csv_budget(chemin: Path) -> list[LigneBudget]:
    """
    Charge un CSV de budget avec colonnes : code,libelle,type,budget,realise[,periode]
    type attendu : produit | charge | investissement
    """
    lignes = []
    with chemin.open(encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        for row in reader:
            try:
                lignes.append(LigneBudget(
                    code=row["code"],
                    libelle=row["libelle"],
                    type_ligne=row["type"],
                    budget=float(row["budget"]),
                    realise=float(row.get("realise", 0) or 0),
                    periode=row.get("periode", ""),
                ))
            except (KeyError, ValueError) as e:
                print(f"  Ligne ignorée : {e}", file=sys.stderr)
    return lignes


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyse budget vs réel. Charge un CSV ou utilise des données d'exemple."
    )
    parser.add_argument("--fichier", default=None, help="CSV budget (sep=;, colonnes: code;libelle;type;budget;realise)")
    parser.add_argument("--exemple", action="store_true", help="Exemple avec données fictives")
    parser.add_argument("--forecast", action="store_true", help="Afficher le rolling forecast")
    args = parser.parse_args()

    if args.exemple or args.fichier is None:
        lignes = [
            LigneBudget("CA", "Chiffre d'affaires", "produit", 500_000, 520_000, "2024"),
            LigneBudget("SER", "Prestations services", "produit", 200_000, 185_000, "2024"),
            LigneBudget("MS", "Masse salariale", "charge", 350_000, 358_000, "2024"),
            LigneBudget("LOCA", "Loyers", "charge", 60_000, 60_000, "2024"),
            LigneBudget("MARK", "Marketing", "charge", 40_000, 55_000, "2024"),
            LigneBudget("INFO", "Informatique", "investissement", 30_000, 28_000, "2024"),
        ]
        print("  [Mode exemple — données fictives]\n")
    else:
        lignes = _charger_csv_budget(Path(args.fichier))

    res = analyse_budget(lignes)

    print("\n── Budget vs Réel ────────────────────────────────────────────────────────")
    print(f"  Budget total           : {fmt_eur(res['total_budget'])}")
    print(f"  Réalisé total          : {fmt_eur(res['total_realise'])}")
    ecart = res["ecart_global"]
    signe = "+" if ecart >= 0 else ""
    print(f"  Écart global           : {signe}{fmt_eur(ecart)}")
    print(f"  Taux de réalisation    : {fmt_pct(res['taux_realisation'])}")

    if res["detail_par_type"]:
        print("\n  Par type :")
        for typ, vals in res["detail_par_type"].items():
            e = round(vals["realise"] - vals["budget"], 2)
            signe2 = "+" if e >= 0 else ""
            print(f"    {typ:<20s} budget {fmt_eur(vals['budget'])} | réalisé {fmt_eur(vals['realise'])} | écart {signe2}{fmt_eur(e)}")

    if res["alertes"]:
        print(f"\n  {'─' * 60}")
        for alerte in res["alertes"]:
            print(f"  ⚠  {alerte}")

    if res["lignes_critiques"]:
        print("\n  Lignes à surveiller (écart > 10 %) :")
        for lc in res["lignes_critiques"]:
            signe3 = "+" if lc["ecart_pct"] >= 0 else ""
            print(f"    {lc['libelle']:<30s} {signe3}{lc['ecart_pct']:.1%}  [{lc['sens']}]")

    if args.forecast:
        budget_mensuel = res["total_budget"] / 12
        realise_ytd = [res["total_realise"] / 12] * 3
        rf = rolling_forecast(realise_ytd, budget_mensuel, 9)
        print("\n── Rolling Forecast (hypothèse : 3 mois écoulés) ─────────────────────────")
        print(f"  Réalisé YTD            : {fmt_eur(rf['realise_ytd'])}")
        print(f"  Forecast restant       : {fmt_eur(rf['forecast_restant'])}")
        print(f"  TOTAL FORECAST ANNUEL  : {fmt_eur(rf['total_forecast_annuel'])}")

    print()


if __name__ == "__main__":
    main()
