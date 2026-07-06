"""Tests du suivi budgétaire."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.budget import (  # noqa: E402
    LigneBudget,
    analyse_budget,
    kpi_dashboard,
    rolling_forecast,
)


class TestLigneBudget:
    def test_ecart_valeur(self) -> None:
        lb = LigneBudget("CA", "CA", "produit", 100_000, 105_000)
        assert lb.ecart_valeur == 5_000.0

    def test_sens_produit_favorable(self) -> None:
        lb = LigneBudget("CA", "CA", "produit", 100_000, 110_000)
        assert lb.sens == "favorable"

    def test_sens_charge_defavorable(self) -> None:
        lb = LigneBudget("CH", "Charges", "charge", 50_000, 55_000)
        assert lb.sens == "defavorable"

    def test_sens_charge_favorable(self) -> None:
        lb = LigneBudget("CH", "Charges", "charge", 50_000, 45_000)
        assert lb.sens == "favorable"


class TestAnalyseBudget:
    def test_alerte_derive_elevee(self) -> None:
        lignes = [
            LigneBudget("CH", "Charges", "charge", 100_000, 115_000),
        ]
        res = analyse_budget(lignes)
        assert len(res["alertes"]) > 0

    def test_pas_alerte_si_ecart_faible(self) -> None:
        lignes = [LigneBudget("CA", "CA", "produit", 100_000, 102_000)]
        res = analyse_budget(lignes)
        assert len(res["alertes"]) == 0

    def test_taux_realisation(self) -> None:
        lignes = [LigneBudget("CA", "CA", "produit", 100_000, 90_000)]
        res = analyse_budget(lignes)
        assert abs(res["taux_realisation"] - 0.9) < 0.001


class TestRollingForecast:
    def test_rolling_forecast(self) -> None:
        rf = rolling_forecast([45_000, 48_000, 52_000], 50_000, 9)
        assert rf["realise_ytd"] == 145_000.0
        assert rf["forecast_restant"] == 450_000.0
        assert rf["total_forecast_annuel"] == 595_000.0

    def test_mois_ecoules(self) -> None:
        rf = rolling_forecast([10_000] * 6, 10_000, 6)
        assert rf["nb_mois_ecoules"] == 6
        assert rf["nb_mois_restants"] == 6


class TestKPIDashboard:
    def test_structure_dashboard(self) -> None:
        kpi = kpi_dashboard(2_000_000, 1_900_000, 1_700_000, 1_600_000, 150_000, 25)
        assert "CA réel" in kpi
        assert "Résultat réel" in kpi
        assert "Trésorerie" in kpi
