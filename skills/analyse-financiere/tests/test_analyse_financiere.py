"""Tests des ratios d'analyse financière."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.analyse_financiere import (  # noqa: E402
    capacite_remboursement,
    delai_paiement_clients,
    delai_paiement_fournisseurs,
    marge_ebitda,
    marge_nette,
    ratio_autonomie_financiere,
    ratio_endettement,
    ratio_liquidite_courante,
    ratio_liquidite_immediate,
    ratio_liquidite_rapide,
    roa,
    roe,
    rotation_stocks,
    tableau_ratios,
)


class TestLiquidite:
    def test_liquidite_courante(self) -> None:
        assert ratio_liquidite_courante(500_000, 300_000) == round(500_000/300_000, 4)

    def test_liquidite_rapide_inferieure_courante(self) -> None:
        lc = ratio_liquidite_courante(500_000, 300_000)
        lr = ratio_liquidite_rapide(500_000, 100_000, 300_000)
        assert lr < lc

    def test_denominateur_zero(self) -> None:
        with pytest.raises(ValueError):
            ratio_liquidite_courante(500_000, 0)

    def test_liquidite_immediate(self) -> None:
        assert ratio_liquidite_immediate(80_000, 300_000) == round(80_000/300_000, 4)


class TestSolvabilite:
    def test_autonomie_financiere(self) -> None:
        r = ratio_autonomie_financiere(800_000, 1_500_000)
        assert abs(r - round(800_000/1_500_000, 4)) < 1e-9

    def test_endettement_eleve(self) -> None:
        r = ratio_endettement(2_000_000, 500_000)
        assert r == 4.0

    def test_capacite_remboursement(self) -> None:
        r = capacite_remboursement(600_000, 200_000)
        assert r == 3.0


class TestRentabilite:
    def test_roe(self) -> None:
        r = roe(120_000, 800_000)
        assert abs(r - 0.15) < 1e-4

    def test_roa(self) -> None:
        r = roa(120_000, 1_500_000)
        assert abs(r - round(120_000/1_500_000, 4)) < 1e-9

    def test_marge_nette(self) -> None:
        r = marge_nette(120_000, 2_000_000)
        assert abs(r - 0.06) < 1e-4

    def test_marge_ebitda(self) -> None:
        r = marge_ebitda(250_000, 2_000_000)
        assert abs(r - 0.125) < 1e-4


class TestActivite:
    def test_rotation_stocks(self) -> None:
        r = rotation_stocks(1_200_000, 150_000)
        assert r == 8.0

    def test_delai_clients(self) -> None:
        r = delai_paiement_clients(200_000, 2_000_000)
        assert abs(r - 36.5) < 0.1

    def test_delai_fournisseurs(self) -> None:
        r = delai_paiement_fournisseurs(100_000, 800_000)
        assert abs(r - round(100_000/800_000*365, 1)) < 0.1


class TestTableauRatios:
    def test_tableau_complet(self) -> None:
        bilan = {
            "actif_circulant": 500_000, "stocks": 150_000, "disponibilites": 80_000,
            "dettes_court_terme": 300_000, "capitaux_propres": 800_000,
            "total_actif": 1_500_000, "total_passif": 1_500_000,
            "dettes_financieres": 400_000, "creances_clients": 200_000,
            "dettes_fournisseurs": 100_000,
        }
        cr = {
            "chiffre_affaires": 2_000_000, "resultat_net": 120_000,
            "ebit": 180_000, "ebitda": 250_000, "cout_ventes": 1_200_000,
            "achats_ttc": 800_000,
        }
        ratios = tableau_ratios(bilan, cr)
        assert len(ratios) >= 8
        noms = [r["nom"] for r in ratios]
        assert "liquidite_courante" in noms
        assert "roe" in noms
        assert "marge_nette" in noms
