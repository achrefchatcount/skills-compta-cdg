"""Tests des calculs de paie française."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.paie import (  # noqa: E402
    SMIC_MENSUEL_2024,
    calculer_bulletin,
    charge_totale_annuelle,
    conges_payes,
)


class TestBulletinPaie:
    def test_net_inferieur_brut(self) -> None:
        res = calculer_bulletin(3000.0, "non_cadre")
        assert res["net_avant_impot"] < 3000.0

    def test_cout_employeur_superieur_brut(self) -> None:
        res = calculer_bulletin(3000.0, "non_cadre")
        assert res["cout_employeur"] > 3000.0

    def test_structure_retour(self) -> None:
        res = calculer_bulletin(2000.0, "cadre")
        assert "cotisations_salariales" in res
        assert "cotisations_patronales" in res
        assert "net_avant_impot" in res
        assert "cout_employeur" in res

    def test_brut_negatif_leve_erreur(self) -> None:
        with pytest.raises(ValueError):
            calculer_bulletin(-100.0)

    def test_smic_calcul(self) -> None:
        res = calculer_bulletin(SMIC_MENSUEL_2024, "non_cadre")
        assert res["net_avant_impot"] > 0
        assert res["net_avant_impot"] < SMIC_MENSUEL_2024

    def test_cadre_a_apec(self) -> None:
        res = calculer_bulletin(4000.0, "cadre")
        assert "apec" in res["cotisations_salariales"]

    def test_non_cadre_pas_apec(self) -> None:
        res = calculer_bulletin(2500.0, "non_cadre")
        assert "apec" not in res["cotisations_salariales"]

    def test_coherence_net_plus_cotisations_sal_egale_brut(self) -> None:
        brut = 3500.0
        res = calculer_bulletin(brut, "non_cadre")
        reconstitue = round(res["net_avant_impot"] + res["total_cotisations_salariales"], 2)
        assert abs(reconstitue - brut) < 0.05

    def test_coherence_cout_employeur(self) -> None:
        brut = 3000.0
        res = calculer_bulletin(brut, "non_cadre")
        attendu = round(brut + res["total_cotisations_patronales"], 2)
        assert abs(res["cout_employeur"] - attendu) < 0.05


class TestCongesPaies:
    def test_cp_5_jours(self) -> None:
        indemnite = conges_payes(3000.0, 5, nb_jours_travailles_ref=26)
        assert abs(indemnite - round(3000.0 / 26 * 5, 2)) < 0.01

    def test_ref_zero_leve_erreur(self) -> None:
        with pytest.raises(ValueError):
            conges_payes(3000.0, 5, nb_jours_travailles_ref=0)


class TestChargeAnnuelle:
    def test_cout_annuel_superieur_mensuel_fois_12(self) -> None:
        res = charge_totale_annuelle(3000.0, "non_cadre", 12)
        assert res["cout_total_annuel"] > 3000.0 * 12

    def test_13e_mois(self) -> None:
        res12 = charge_totale_annuelle(3000.0, "non_cadre", 12)
        res13 = charge_totale_annuelle(3000.0, "non_cadre", 13)
        assert res13["cout_total_annuel"] > res12["cout_total_annuel"]
