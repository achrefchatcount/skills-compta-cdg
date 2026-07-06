"""
Démo et ré-export des indicateurs financiers fr_finance.

Ce module sert à la fois de démonstration et de point d'entrée pour les scripts
du skill ; il ré-exporte toutes les fonctions de shared.fr_finance.metrics.
"""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.metrics import (  # noqa: E402, F401
    balance_agee,
    bfr,
    dso,
    ebe,
    ecart_budgetaire,
    fmt_eur,
    fmt_pct,
    marge_brute,
    marge_commerciale,
    taux_marge,
    taux_marque,
    valeur_ajoutee,
    verifier_coherence_paiements,
    verifier_marges,
)


def demo() -> None:
    """Affiche une démonstration commentée de chaque indicateur."""
    print("═" * 60)
    print("  DÉMONSTRATION DES INDICATEURS — fr_finance")
    print("═" * 60)

    # Formatage
    print("\n▶ Formatage")
    print(f"  fmt_eur(1234.56)  = {fmt_eur(1234.56)}")
    print(f"  fmt_pct(0.1234)   = {fmt_pct(0.1234)}")

    # Marges
    print("\n▶ Marges (PV=100, CA=75)")
    pv, ca = 100.0, 75.0
    mb = marge_brute(pv, ca)
    tm = taux_marge(pv, ca)
    tmq = taux_marque(pv, ca)
    print(f"  marge_brute       = {fmt_eur(mb)}")
    print(f"  taux_marge        = {fmt_pct(tm)}  (base coût)")
    print(f"  taux_marque       = {fmt_pct(tmq)}  (base prix vente)")
    print("  ⚠ taux_marge ≠ taux_marque — ne jamais confondre !")

    # DSO
    print("\n▶ DSO (créances=50 000 €, CA TTC=200 000 €, 30 j)")
    d = dso(50_000, 200_000, 30)
    print(f"  DSO               = {d:.1f} jours")

    # Écart budgétaire
    print("\n▶ Écart budgétaire CHARGE (réel=9 500, budget=10 000)")
    ec = ecart_budgetaire(9_500, 10_000, nature="charge")
    print(f"  écart_valeur      = {fmt_eur(ec['ecart_valeur'])}")
    print(f"  écart_pct         = {fmt_pct(ec['ecart_pct'])}")
    print(f"  sens              = {ec['sens']}")

    # SIG
    print("\n▶ SIG")
    mc = marge_commerciale(300_000, 150_000)
    va = valeur_ajoutee(mc, 50_000, 80_000)
    eb = ebe(va, 5_000, 12_000, 80_000)
    bfr_val = bfr(30_000, 50_000, 40_000)
    print(f"  marge_commerciale = {fmt_eur(mc)}")
    print(f"  valeur_ajoutee    = {fmt_eur(va)}")
    print(f"  EBE               = {fmt_eur(eb)}")
    print(f"  BFR               = {fmt_eur(bfr_val)}")

    print("\n" + "═" * 60)


if __name__ == "__main__":
    demo()
