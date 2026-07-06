"""Tests des amortissements et immobilisations PCG."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.immobilisations import (  # noqa: E402
    Immobilisation,
    calculer_tableau_amortissement,
    dotation_lineaire,
    plus_value_cession,
    taux_degressif,
    taux_lineaire,
    valeur_nette_comptable,
)


class TestTauxAmortissement:
    def test_taux_lineaire_5ans(self) -> None:
        assert abs(taux_lineaire(5) - 0.20) < 1e-9

    def test_taux_lineaire_duree_zero(self) -> None:
        with pytest.raises(ValueError):
            taux_lineaire(0)

    def test_taux_degressif_5ans(self) -> None:
        t = taux_degressif(5)
        assert abs(t - 0.20 * 1.75) < 1e-9

    def test_dotation_lineaire(self) -> None:
        assert dotation_lineaire(10000.0, 5) == 2000.0


class TestTableauAmortissement:
    def test_lineaire_5ans_somme_valeur_origine(self) -> None:
        tableau = calculer_tableau_amortissement(10000.0, 5, "lineaire")
        assert len(tableau) == 5
        somme = sum(lg.dotation for lg in tableau)
        assert abs(somme - 10000.0) < 0.05

    def test_lineaire_vnc_finale_zero(self) -> None:
        tableau = calculer_tableau_amortissement(10000.0, 5, "lineaire")
        assert abs(tableau[-1].valeur_fin) < 0.01

    def test_degressif_5ans_cumul_coherent(self) -> None:
        tableau = calculer_tableau_amortissement(10000.0, 5, "degressif")
        assert len(tableau) == 5
        somme = sum(lg.dotation for lg in tableau)
        assert abs(somme - 10000.0) < 0.05

    def test_degressif_premiere_annee_superieure_lineaire(self) -> None:
        lin = calculer_tableau_amortissement(10000.0, 5, "lineaire")
        deg = calculer_tableau_amortissement(10000.0, 5, "degressif")
        assert deg[0].dotation > lin[0].dotation


class TestVNC:
    def test_vnc_fin_annee_1(self) -> None:
        immo = Immobilisation("Test", 10000.0, "2020-01-01", 5, "lineaire")
        vnc = valeur_nette_comptable(immo, 1)
        assert abs(vnc - 8000.0) < 0.01

    def test_vnc_debut_zero(self) -> None:
        immo = Immobilisation("Test", 10000.0, "2020-01-01", 5, "lineaire")
        assert valeur_nette_comptable(immo, 0) == 10000.0


class TestCession:
    def test_plus_value(self) -> None:
        res = plus_value_cession(6000.0, 4000.0)
        assert res["resultat"] == 2000.0
        assert res["type"] == "plus-value"

    def test_moins_value(self) -> None:
        res = plus_value_cession(2000.0, 4000.0)
        assert res["resultat"] == -2000.0
        assert res["type"] == "moins-value"

    def test_cession_a_vnc(self) -> None:
        res = plus_value_cession(4000.0, 4000.0)
        assert res["type"] == "neutre"
