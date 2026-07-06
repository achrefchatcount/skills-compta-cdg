"""
CLI de consolidation — périmètre et écarts d'acquisition.

Usage :
    python consolider.py --aide
"""
from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shared.fr_finance.consolidation import (  # noqa: E402
    EntiteConsolidee,
    ecart_acquisition,
    perimetre_vers_df,
)
from shared.fr_finance.metrics import fmt_eur  # noqa: E402


def demo() -> None:
    """Démo : périmètre type avec 3 entités."""
    entites = [
        EntiteConsolidee("Filiale A", "123456789", 0.80, 0.80, "integration_globale"),
        EntiteConsolidee("Filiale B", "987654321", 0.35, 0.35, "mise_en_equivalence"),
        EntiteConsolidee("JV France", "456789123", 0.50, 0.50, "integration_proportionnelle"),
    ]

    print("\n── Périmètre de consolidation ───────────────────")
    df = perimetre_vers_df(entites)
    print(df.to_string(index=False))

    print("\n── Écarts d'acquisition ─────────────────────────")
    exemples = [
        ("Filiale A", 5_000_000, 4_200_000),
        ("Filiale B", 1_200_000, 1_500_000),
    ]
    for nom, prix, actif_net in exemples:
        res = ecart_acquisition(prix, actif_net)
        print(
            f"  {nom:<15s}: prix={fmt_eur(prix)}, actif net={fmt_eur(actif_net)}, "
            f"écart={fmt_eur(res['ecart'])} ({res['type']})"
        )


if __name__ == "__main__":
    demo()
