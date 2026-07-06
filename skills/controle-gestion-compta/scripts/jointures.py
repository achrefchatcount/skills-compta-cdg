"""
CLI de détection de clés de jointure entre deux fichiers comptables.

Usage :
    python jointures.py fichier_a.csv fichier_b.csv
    python jointures.py factures.xlsx clients.csv --join ref_client id_client
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.cleaning import charger_csv  # noqa: E402
from shared.fr_finance.joins import detecter_cles_jointure, rapport_jointure  # noqa: E402


def main() -> None:
    """Point d'entrée CLI."""
    parser = argparse.ArgumentParser(
        description="Détecte les clés de jointure entre deux fichiers comptables."
    )
    parser.add_argument("fichier_a", help="Premier fichier (CSV ou Excel)")
    parser.add_argument("fichier_b", help="Second fichier (CSV ou Excel)")
    parser.add_argument(
        "--join",
        nargs=2,
        metavar=("COL_A", "COL_B"),
        help="Effectue la jointure sur les colonnes spécifiées et vérifie les lignes",
    )
    args = parser.parse_args()

    chemin_a, chemin_b = Path(args.fichier_a), Path(args.fichier_b)
    for c in (chemin_a, chemin_b):
        if not c.exists():
            print(f"ERREUR : fichier introuvable : {c}", file=sys.stderr)
            sys.exit(1)

    print(f"Chargement de {chemin_a.name}…")
    df_a = charger_csv(chemin_a)
    print(f"  {len(df_a)} lignes × {len(df_a.columns)} colonnes")

    print(f"Chargement de {chemin_b.name}…")
    df_b = charger_csv(chemin_b)
    print(f"  {len(df_b)} lignes × {len(df_b.columns)} colonnes")

    print("\n── Détection des clés de jointure ──────────────────────")
    candidats = detecter_cles_jointure(df_a, df_b, chemin_a.stem, chemin_b.stem)

    if not candidats:
        print(
            "\nAucune clé fiable détectée.\n"
            f"Colonnes de {chemin_a.stem} : {', '.join(df_a.columns.tolist())}\n"
            f"Colonnes de {chemin_b.stem} : {', '.join(df_b.columns.tolist())}\n"
            "→ Veuillez indiquer manuellement la correspondance de colonnes."
        )
        sys.exit(0)

    print(f"\n{len(candidats)} candidat(s) trouvé(s) :\n")
    for i, c in enumerate(candidats, 1):
        tag = " ★ clé métier" if c.est_cle_metier else ""
        print(
            f"  {i}. {c.col_gauche!r} ({chemin_a.stem})"
            f" ↔ {c.col_droite!r} ({chemin_b.stem})"
            f" — ratio={c.ratio:.2f}, intersection={c.taille_intersection}{tag}"
        )

    if args.join:
        col_a, col_b = args.join
        print(f"\n── Jointure : {col_a!r} ↔ {col_b!r} ──────────────────")

        cand = next(
            (c for c in candidats if c.col_gauche == col_a and c.col_droite == col_b),
            None,
        )
        if cand is None:
            from shared.fr_finance.joins import CandidatJointure

            cand = CandidatJointure(
                col_gauche=col_a,
                col_droite=col_b,
                ratio=0.0,
                taille_intersection=0,
                est_cle_metier=False,
            )

        rapport = rapport_jointure(df_a, df_b, cand)
        print(f"  Lignes {chemin_a.stem}  : {rapport['nb_lignes_avant_g']}")
        print(f"  Lignes {chemin_b.stem}  : {rapport['nb_lignes_avant_d']}")
        print(f"  Lignes après jointure : {rapport['nb_lignes_apres']}")
        if rapport["alerte_cartesien"]:
            print(f"\n  ⚠ {rapport['alerte_cartesien']}")


if __name__ == "__main__":
    main()
