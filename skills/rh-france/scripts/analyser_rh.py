"""CLI d'analyse RH — masse salariale, turnover, absentéisme, budget formation."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.metrics import fmt_eur  # noqa: E402
from shared.fr_finance.rh import (  # noqa: E402
    Employe,
    absenteisme,
    masse_salariale,
    plan_formation_budget,
    taux_turnover,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyse RH : masse salariale, turnover, absentéisme, formation."
    )
    subparsers = parser.add_subparsers(dest="commande", required=True)

    # sous-commande masse-salariale
    p_ms = subparsers.add_parser("masse-salariale", help="Calcule la masse salariale annuelle.")
    p_ms.add_argument("--salaire-moyen", type=float, required=True, help="Salaire brut mensuel moyen")
    p_ms.add_argument("--nb-employes", type=int, required=True)
    p_ms.add_argument("--statut", choices=["cadre", "non_cadre"], default="non_cadre")
    p_ms.add_argument("--nb-mois", type=int, default=12)

    # sous-commande turnover
    p_to = subparsers.add_parser("turnover", help="Calcule le taux de turnover annuel.")
    p_to.add_argument("--debut", type=int, required=True, help="Effectif début de période")
    p_to.add_argument("--fin", type=int, required=True, help="Effectif fin de période")
    p_to.add_argument("--departs", type=int, required=True)
    p_to.add_argument("--arrivees", type=int, required=True)

    # sous-commande absenteisme
    p_abs = subparsers.add_parser("absenteisme", help="Calcule le taux d'absentéisme.")
    p_abs.add_argument("--jours-absences", type=float, required=True)
    p_abs.add_argument("--jours-theoriques", type=float, required=True)

    # sous-commande formation
    p_fo = subparsers.add_parser("formation", help="Budget formation légal.")
    p_fo.add_argument("--masse-salariale", type=float, required=True)

    args = parser.parse_args()

    if args.commande == "masse-salariale":
        effectifs = [
            Employe(f"M{i:03d}", f"Salarié {i}", args.statut, args.salaire_moyen, "2020-01-01")
            for i in range(1, args.nb_employes + 1)
        ]
        res = masse_salariale(effectifs, args.nb_mois)
        print("\n── Masse salariale ───────────────────────────────────────────────────────")
        print(f"  Effectif               : {res['nb_employes']} salariés ({args.statut})")
        print(f"  Salaire moyen          : {fmt_eur(args.salaire_moyen)}/mois")
        print(f"  Brut annuel total      : {fmt_eur(res['total_brut_annuel'])}")
        print(f"  Charges patronales     : {fmt_eur(res['total_charges_patronales'])}")
        print(f"  COÛT TOTAL ANNUEL      : {fmt_eur(res['cout_total_annuel'])}")
        coeff = res["cout_total_annuel"] / res["total_brut_annuel"] if res["total_brut_annuel"] else 1
        print(f"  Coefficient chargé     : ×{coeff:.2f}")

    elif args.commande == "turnover":
        t = taux_turnover(args.debut, args.fin, args.departs, args.arrivees)
        print("\n── Taux de turnover ──────────────────────────────────────────────────────")
        print(f"  Effectif début / fin   : {args.debut} / {args.fin}")
        print(f"  Départs / Arrivées     : {args.departs} / {args.arrivees}")
        print(f"  TAUX DE TURNOVER       : {t:.1f} %")
        if t < 5:
            print("  → Très stable (< 5 %)")
        elif t < 15:
            print("  → Normal (5–15 %)")
        elif t < 25:
            print("  → Élevé — à surveiller (15–25 %)")
        else:
            print("  → CRITIQUE (> 25 %) — investigation requise")

    elif args.commande == "absenteisme":
        res = absenteisme(args.jours_absences, args.jours_theoriques)
        print("\n── Absentéisme ───────────────────────────────────────────────────────────")
        print(f"  Jours absences         : {args.jours_absences:.0f}")
        print(f"  Jours théoriques       : {args.jours_theoriques:.0f}")
        print(f"  TAUX D'ABSENTÉISME     : {res['taux_pct']:.2f} %")
        print(f"  {res['interpretation']}")

    elif args.commande == "formation":
        res = plan_formation_budget(args.masse_salariale)
        print("\n── Budget formation légal ────────────────────────────────────────────────")
        print(f"  Masse salariale base   : {fmt_eur(res['masse_salariale_base'])}")
        print(f"  Taux légal             : {res['taux_legal']}")
        print(f"  CONTRIBUTION MINIMALE  : {fmt_eur(res['contribution_legale_minimale'])}")
        print(f"  Budget recommandé ×1,5 : {fmt_eur(res['budget_recommande'])}")

    print()


if __name__ == "__main__":
    main()
