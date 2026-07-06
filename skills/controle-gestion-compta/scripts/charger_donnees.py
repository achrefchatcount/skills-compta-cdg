"""
CLI de chargement et nettoyage des exports comptables français.

Usage :
    python charger_donnees.py fichier.csv --resume
    python charger_donnees.py fichier.csv --to-csv sortie.csv
    python charger_donnees.py fichier.csv --to-sqlite base.db --table factures
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Permet d'importer shared depuis le repo ou depuis un .skill packagé
_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.cleaning import charger_csv, resume_metier  # noqa: E402
from shared.fr_finance.metrics import fmt_eur  # noqa: E402


def main() -> None:
    """Point d'entrée CLI."""
    parser = argparse.ArgumentParser(
        description="Charge et nettoie un export comptable français."
    )
    parser.add_argument("fichier", help="Chemin vers le fichier CSV ou Excel")
    parser.add_argument("--resume", action="store_true", help="Afficher le résumé métier")
    parser.add_argument("--to-csv", metavar="SORTIE", help="Exporter le DataFrame nettoyé en CSV")
    parser.add_argument("--to-sqlite", metavar="BASE", help="Exporter vers une base SQLite")
    parser.add_argument(
        "--table",
        default="donnees",
        help="Nom de la table SQLite (défaut : donnees)",
    )
    args = parser.parse_args()

    chemin = Path(args.fichier)
    if not chemin.exists():
        print(f"ERREUR : fichier introuvable : {chemin}", file=sys.stderr)
        sys.exit(1)

    print(f"Chargement de {chemin.name}…")
    df = charger_csv(chemin)
    print(f"  {len(df)} lignes × {len(df.columns)} colonnes chargées.")
    print(f"  Colonnes : {', '.join(df.columns.tolist())}")

    if args.resume:
        print("\n── Résumé métier ──────────────────────────────────")
        res = resume_metier(df)
        print(f"  Lignes          : {res['nb_lignes']}")
        if res["nb_tiers"]:
            print(f"  Tiers/clients   : {res['nb_tiers']}")
        if res["periode_min"]:
            print(f"  Période         : {res['periode_min']} → {res['periode_max']}")
        if res["total_facture"] is not None:
            print(f"  Total facturé   : {fmt_eur(res['total_facture'])}")
        if res["total_paye"] is not None:
            print(f"  Total payé      : {fmt_eur(res['total_paye'])}")
        if res["total_impaye"] is not None:
            print(f"  Total impayé    : {fmt_eur(res['total_impaye'])}")
        if res["nb_lignes_retard"] is not None:
            print(f"  Lignes en retard: {res['nb_lignes_retard']}")

    if args.to_csv:
        sortie = Path(args.to_csv)
        df.to_csv(sortie, index=False, encoding="utf-8-sig")
        print(f"\nFichier nettoyé exporté : {sortie}")

    if args.to_sqlite:
        import sqlalchemy

        engine = sqlalchemy.create_engine(f"sqlite:///{args.to_sqlite}")
        df.to_sql(args.table, engine, if_exists="replace", index=False)
        print(f"\nDonnées exportées dans {args.to_sqlite} (table '{args.table}')")


if __name__ == "__main__":
    main()
