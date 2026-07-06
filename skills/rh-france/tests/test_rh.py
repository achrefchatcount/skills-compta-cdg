"""Tests des indicateurs RH."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.rh import (  # noqa: E402
    Employe,
    absenteisme,
    cout_recrutement,
    masse_salariale,
    plan_formation_budget,
    taux_turnover,
)


class TestTurnover:
    def test_turnover_calcul(self) -> None:
        t = taux_turnover(effectif_debut=100, effectif_fin=95, nb_departs=10, nb_arrivees=5)
        assert abs(t - (10+5)/2/97.5*100) < 0.01

    def test_effectif_zero_leve_erreur(self) -> None:
        with pytest.raises(ValueError):
            taux_turnover(0, 0, 0, 0)


class TestRecrutement:
    def test_cout_recrutement(self) -> None:
        res = cout_recrutement(3000.0, 2.0, 1000.0)
        assert res["cout_vacance_poste"] == 6000.0
        assert res["cout_total_estime"] == 7000.0


class TestAbsenteisme:
    def test_taux_faible(self) -> None:
        res = absenteisme(50, 2000)
        assert res["taux_pct"] == 2.5
        assert "Faible" in res["interpretation"]

    def test_taux_eleve(self) -> None:
        res = absenteisme(150, 2000)
        assert res["taux_pct"] == 7.5
        assert "élevé" in res["interpretation"]

    def test_reference_zero_leve_erreur(self) -> None:
        with pytest.raises(ValueError):
            absenteisme(10, 0)


class TestFormation:
    def test_budget_formation(self) -> None:
        res = plan_formation_budget(500_000.0)
        assert res["contribution_legale_minimale"] == round(500_000 * 0.011, 2)
        assert res["budget_recommande"] > res["contribution_legale_minimale"]


class TestMasseSalariale:
    def test_masse_salariale_simple(self) -> None:
        effectifs = [
            Employe("M001", "Dupont", "non_cadre", 2500.0, "2020-01-01"),
            Employe("M002", "Martin", "cadre", 5000.0, "2019-06-01"),
        ]
        res = masse_salariale(effectifs)
        assert res["nb_employes"] == 2
        assert res["total_brut_annuel"] > 0
        assert res["cout_total_annuel"] > res["total_brut_annuel"]
