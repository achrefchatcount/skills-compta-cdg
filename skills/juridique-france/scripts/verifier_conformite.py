"""CLI de vérification de conformité LME et seuils sociaux."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.juridique import (  # noqa: E402
    DELAI_MAX_STANDARD_JOURS,
    categorie_entreprise,
    seuils_sociaux_applicables,
    verifier_delai_paiement,
)
from shared.fr_finance.metrics import fmt_eur  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Vérification conformité LME et seuils légaux.")
    subparsers = parser.add_subparsers(dest="commande", required=True)

    p_fac = subparsers.add_parser("facture", help="Vérifier une facture LME.")
    p_fac.add_argument("--date-facture", required=True, help="YYYY-MM-DD")
    p_fac.add_argument("--date-echeance", required=True, help="YYYY-MM-DD")
    p_fac.add_argument("--montant-ht", type=float, default=0.0)
    p_fac.add_argument("--ref", default="")
    p_fac.add_argument("--secteur", choices=["standard", "alimentaire"], default="standard")

    p_soc = subparsers.add_parser("seuils", help="Seuils sociaux pour un effectif donné.")
    p_soc.add_argument("effectif", type=int, help="Nombre de salariés ETP")

    p_cat = subparsers.add_parser("categorie", help="Catégorie légale de l'entreprise.")
    p_cat.add_argument("--ca", type=float, required=True)
    p_cat.add_argument("--bilan", type=float, required=True)
    p_cat.add_argument("--salaries", type=int, required=True)

    args = parser.parse_args()

    if args.commande == "facture":
        res = verifier_delai_paiement(
            args.date_facture, args.date_echeance,
            montant_ht=args.montant_ht, reference=args.ref, secteur=args.secteur
        )
        print(f"\n── Conformité LME — {args.ref or 'Facture'} ─────────────────────────────────")
        print(f"  Date facture           : {res.date_facture}")
        print(f"  Date échéance          : {res.date_echeance}")
        print(f"  Délai contractuel      : {res.delai_contractuel_jours} jours")
        print(f"  Délai légal max        : {DELAI_MAX_STANDARD_JOURS} jours ({args.secteur})")
        print(f"  Conforme LME           : {'✓ OUI' if res.conforme_lme else '✗ NON'}")
        if res.en_retard:
            print(f"  Retard                 : {res.retard_jours} jour(s)")
            print(f"  Pénalités estimées     : {fmt_eur(res.penalites_dues)}")
            print(f"  Indemnité forfaitaire  : {fmt_eur(res.indemnite_recouvrement)}")
        print(f"\n  → {res.message}")

    elif args.commande == "seuils":
        seuils = seuils_sociaux_applicables(args.effectif)
        print(f"\n── Seuils sociaux — {args.effectif} salariés ─────────────────────────────────")
        for s in seuils:
            statut = "✓ Franchi" if s["franchi"] else "⚡ Prochain"
            print(f"  [{statut}] Seuil {s['seuil']} sal. : {s['obligations']}")

    elif args.commande == "categorie":
        cat = categorie_entreprise(args.ca, args.bilan, args.salaries)
        print("\n── Catégorie d'entreprise ────────────────────────────────────────────────")
        print(f"  CA            : {fmt_eur(args.ca)}")
        print(f"  Bilan         : {fmt_eur(args.bilan)}")
        print(f"  Salariés      : {args.salaries}")
        print(f"  CATÉGORIE     : {cat.upper()}")

    print()


if __name__ == "__main__":
    main()
