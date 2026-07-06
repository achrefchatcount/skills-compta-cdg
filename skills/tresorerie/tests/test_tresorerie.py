"""Tests du plan de trésorerie et rapprochement bancaire."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.tresorerie import (  # noqa: E402
    LignePlan,
    alertes_tresorerie,
    plan_tresorerie,
    rapprochement_bancaire,
    solde_previsionnel,
)


class TestPlanTresorerie:
    def test_solde_simple(self) -> None:
        mouvements = [
            LignePlan("2024-01", "Ventes", "encaissement", 10000.0),
            LignePlan("2024-01", "Loyer", "decaissement", 2000.0),
        ]
        plan = plan_tresorerie(5000.0, mouvements)
        assert len(plan) == 1
        assert abs(plan["solde_cumule"].iloc[0] - 13000.0) < 0.01

    def test_solde_previsionnel_coherent(self) -> None:
        enc = [10000.0, 8000.0, 12000.0]
        dec = [5000.0, 6000.0, 7000.0]
        soldes = solde_previsionnel(0.0, enc, dec)
        assert soldes[0] == 5000.0
        assert soldes[1] == 7000.0
        assert soldes[2] == 12000.0

    def test_longueurs_incompatibles(self) -> None:
        with pytest.raises(ValueError):
            solde_previsionnel(0.0, [1000.0], [200.0, 300.0])

    def test_alerte_solde_negatif(self) -> None:
        alertes = alertes_tresorerie([-500.0, 200.0], seuil_alerte=0.0)
        assert len(alertes) == 1
        assert "ALERTE" in alertes[0]

    def test_pas_alerte_solde_positif(self) -> None:
        alertes = alertes_tresorerie([1000.0, 2000.0])
        assert len(alertes) == 0


class TestRapprochementBancaire:
    def test_rapprochement_parfait(self) -> None:
        df_rel = pd.DataFrame({
            "date": ["2024-01-15", "2024-01-20"],
            "montant": [1000.0, -500.0],
            "libelle": ["Virement client", "Loyer"],
        })
        df_com = pd.DataFrame({
            "date": ["2024-01-15", "2024-01-20"],
            "montant": [1000.0, -500.0],
            "libelle": ["Virement client", "Loyer"],
        })
        res = rapprochement_bancaire(df_rel, df_com, "date", "montant", "libelle")
        assert res["nb_ecarts"] == 0

    def test_ecart_detecte(self) -> None:
        """Mois différents → même montant mais clé différente → écart détecté."""
        df_rel = pd.DataFrame({
            "date": ["2024-01-15"],
            "montant": [1000.0],
            "libelle": ["Virement"],
        })
        df_com = pd.DataFrame({
            "date": ["2024-02-15"],  # mois différent = clé différente
            "montant": [1000.0],
            "libelle": ["Virement"],
        })
        res = rapprochement_bancaire(df_rel, df_com, "date", "montant", "libelle")
        assert res["nb_ecarts"] > 0
