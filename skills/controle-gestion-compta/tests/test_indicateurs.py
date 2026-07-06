"""Tests des indicateurs financiers — marges, DSO, écarts, SIG."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.metrics import (  # noqa: E402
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


class TestFormatage:
    def test_fmt_eur_standard(self) -> None:
        assert fmt_eur(1234.56) == "1 234,56 €"

    def test_fmt_eur_zero(self) -> None:
        assert fmt_eur(0.0) == "0,00 €"

    def test_fmt_eur_negatif(self) -> None:
        assert fmt_eur(-500.0) == "-500,00 €"

    def test_fmt_eur_grand_nombre(self) -> None:
        assert fmt_eur(1_000_000.0) == "1 000 000,00 €"

    def test_fmt_pct_standard(self) -> None:
        assert fmt_pct(0.1234) == "12,34 %"

    def test_fmt_pct_zero(self) -> None:
        assert fmt_pct(0.0) == "0,00 %"

    def test_fmt_pct_negatif(self) -> None:
        assert fmt_pct(-0.05) == "-5,00 %"


class TestMarges:
    def test_marge_brute(self) -> None:
        assert marge_brute(100.0, 75.0) == 25.0

    def test_taux_marge_standard(self) -> None:
        """taux_marge = 25/75 ≈ 0.3333"""
        result = taux_marge(100.0, 75.0)
        assert abs(result - (25.0 / 75.0)) < 1e-9

    def test_taux_marque_standard(self) -> None:
        """taux_marque = 25/100 = 0.25"""
        result = taux_marque(100.0, 75.0)
        assert result == 0.25

    def test_marge_vs_marque_differents(self) -> None:
        """Le taux de marge ≠ le taux de marque — piège classique."""
        tm = taux_marge(100.0, 75.0)
        tmq = taux_marque(100.0, 75.0)
        assert tm != tmq
        assert abs(tm - 0.3333) < 0.001  # ~33,33 %
        assert tmq == 0.25               # exactement 25 %

    def test_taux_marge_cout_zero_leve_erreur(self) -> None:
        with pytest.raises(ValueError, match="cout_achat_ht"):
            taux_marge(100.0, 0.0)

    def test_taux_marque_pv_zero_leve_erreur(self) -> None:
        with pytest.raises(ValueError, match="prix_vente_ht"):
            taux_marque(0.0, 75.0)

    def test_marge_negative_alerte(self) -> None:
        alertes = verifier_marges(-0.1)
        assert len(alertes) == 1
        assert "négative" in alertes[0]

    def test_marge_superieure_100_alerte(self) -> None:
        alertes = verifier_marges(1.5)
        assert len(alertes) == 1
        assert "100 %" in alertes[0]

    def test_marge_normale_pas_alerte(self) -> None:
        alertes = verifier_marges(0.33)
        assert len(alertes) == 0


class TestDSO:
    def test_dso_standard(self) -> None:
        """DSO = (50000 / 200000) × 30 = 7,5 jours"""
        result = dso(50_000.0, 200_000.0, 30)
        assert result == 7.5

    def test_dso_ca_zero_leve_erreur(self) -> None:
        with pytest.raises(ValueError, match="ca_ttc"):
            dso(50_000.0, 0.0, 30)

    def test_dso_annuel(self) -> None:
        """DSO sur 365 jours."""
        result = dso(100_000.0, 1_200_000.0, 365)
        assert abs(result - 30.42) < 0.01


class TestBalanceAgee:
    def test_repartition_tranches(self, df_factures_simple) -> None:
        result = balance_agee(df_factures_simple, "montant_ttc", "jours_retard")
        assert len(result) == 5  # 5 tranches
        # jours_retard=[0,15,45,95,0,5,70] → Non échu=2, 1-30=2, 31-60=1, 61-90=1, +90=1
        non_echu = result[result["tranche"] == "Non échu (≤ 0 j)"]
        assert non_echu["nb_factures"].iloc[0] == 2

    def test_total_coherent(self, df_factures_simple) -> None:
        result = balance_agee(df_factures_simple, "montant_ttc", "jours_retard")
        total_tranches = result["nb_factures"].sum()
        assert total_tranches == len(df_factures_simple)


class TestEcartBudgetaire:
    def test_charge_sous_budget_favorable(self) -> None:
        ec = ecart_budgetaire(9_500.0, 10_000.0, nature="charge")
        assert ec["sens"] == "favorable"
        assert ec["ecart_valeur"] == -500.0
        assert abs(ec["ecart_pct"] - (-0.05)) < 1e-9

    def test_charge_sur_budget_defavorable(self) -> None:
        ec = ecart_budgetaire(11_000.0, 10_000.0, nature="charge")
        assert ec["sens"] == "défavorable"

    def test_produit_au_dessus_budget_favorable(self) -> None:
        ec = ecart_budgetaire(105_000.0, 100_000.0, nature="produit")
        assert ec["sens"] == "favorable"

    def test_produit_sous_budget_defavorable(self) -> None:
        ec = ecart_budgetaire(95_000.0, 100_000.0, nature="produit")
        assert ec["sens"] == "défavorable"

    def test_ecart_nul_neutre(self) -> None:
        ec = ecart_budgetaire(10_000.0, 10_000.0, nature="charge")
        assert ec["sens"] == "neutre"
        assert ec["ecart_valeur"] == 0.0

    def test_budget_zero_leve_erreur(self) -> None:
        with pytest.raises(ValueError, match="budget"):
            ecart_budgetaire(1000.0, 0.0)


class TestSIG:
    def test_marge_commerciale(self) -> None:
        assert marge_commerciale(300_000.0, 150_000.0) == 150_000.0

    def test_valeur_ajoutee(self) -> None:
        mc = marge_commerciale(300_000.0, 150_000.0)
        va = valeur_ajoutee(mc, 50_000.0, 80_000.0)
        assert va == 120_000.0

    def test_ebe(self) -> None:
        mc = marge_commerciale(300_000.0, 150_000.0)
        va = valeur_ajoutee(mc, 50_000.0, 80_000.0)
        result = ebe(va, 5_000.0, 12_000.0, 80_000.0)
        assert result == 33_000.0

    def test_bfr_positif(self) -> None:
        """BFR > 0 = besoin de financement."""
        result = bfr(30_000.0, 50_000.0, 40_000.0)
        assert result == 40_000.0

    def test_bfr_negatif(self) -> None:
        """BFR < 0 = ressource (cas grande distribution)."""
        result = bfr(10_000.0, 20_000.0, 80_000.0)
        assert result == -50_000.0


class TestCoherencePaiements:
    def test_coherence_parfaite(self) -> None:
        alertes = verifier_coherence_paiements(10_000.0, 7_000.0, 3_000.0)
        assert len(alertes) == 0

    def test_incoherence_detectee(self) -> None:
        alertes = verifier_coherence_paiements(10_000.0, 7_000.0, 2_000.0)
        assert len(alertes) == 1
        assert "INCOHÉRENCE" in alertes[0]

    def test_tolerance_centimes(self) -> None:
        """Un écart de 0.005 € doit passer sans alerte."""
        alertes = verifier_coherence_paiements(10_000.0, 7_000.0, 2_999.995, tolerance=0.01)
        assert len(alertes) == 0
