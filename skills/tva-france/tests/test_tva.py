"""Tests des calculs TVA française."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.tva import (  # noqa: E402
    TAUX_TVA,
    ca3_depuis_df,
    ht_depuis_ttc,
    tva_a_declarer,
    tva_depuis_ht,
    tva_depuis_ttc,
    verifier_coherence_tva,
)


class TestFormulesTVA:
    def test_tva_depuis_ht_normal(self) -> None:
        assert tva_depuis_ht(100.0, "normal") == 20.0

    def test_tva_depuis_ht_reduit(self) -> None:
        assert tva_depuis_ht(100.0, "reduit") == 5.5

    def test_ht_depuis_ttc_normal(self) -> None:
        assert ht_depuis_ttc(120.0, "normal") == 100.0

    def test_tva_depuis_ttc_normal(self) -> None:
        assert tva_depuis_ttc(120.0, "normal") == 20.0

    def test_coherence_ht_tva_ttc(self) -> None:
        ht = 100.0
        tva = tva_depuis_ht(ht, "normal")
        ttc = ht + tva
        assert abs(ttc - 120.0) < 0.01

    def test_taux_decimal(self) -> None:
        assert tva_depuis_ht(100.0, 0.20) == 20.0

    def test_tous_taux_connus(self) -> None:
        for cle in TAUX_TVA:
            assert tva_depuis_ht(100.0, cle) > 0


class TestCA3:
    def test_ca3_depuis_df(self, df_ventes_simple) -> None:
        recap = ca3_depuis_df(df_ventes_simple, col_ht="montant_ht", col_taux="taux_tva")
        assert len(recap) > 0
        assert "tva_collectee" in recap.columns
        assert recap["tva_collectee"].sum() > 0

    def test_tva_a_declarer_paiement(self) -> None:
        res = tva_a_declarer(500.0, 200.0)
        assert res["tva_nette"] == 300.0
        assert res["type"] == "TVA à payer"

    def test_tva_a_declarer_credit(self) -> None:
        res = tva_a_declarer(100.0, 300.0)
        assert res["tva_nette"] == -200.0
        assert res["type"] == "crédit de TVA"


class TestCoherenceTVA:
    def test_coherence_ok(self) -> None:
        alertes = verifier_coherence_tva(100.0, 20.0, "normal")
        assert len(alertes) == 0

    def test_incoherence_detectee(self) -> None:
        alertes = verifier_coherence_tva(100.0, 25.0, "normal", tolerance=0.01)
        assert len(alertes) == 1
        assert "INCOHÉRENCE" in alertes[0]
