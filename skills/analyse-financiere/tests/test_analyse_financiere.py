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
    interprete_ratio,
    marge_ebitda,
    marge_nette,
    ratio_autonomie_financiere,
    ratio_endettement,
    ratio_liquidite_courante,
    ratio_liquidite_immediate,
    ratio_liquidite_rapide,
    roa,
    roce,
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


class TestCouvertureManquante:
    """Tests additionnels pour monter la couverture à 90%+."""

    def test_liquidite_immediate_denominateur_zero(self) -> None:
        with pytest.raises(ValueError):
            ratio_liquidite_immediate(80_000, 0)

    def test_liquidite_rapide_denominateur_zero(self) -> None:
        with pytest.raises(ValueError):
            ratio_liquidite_rapide(500_000, 100_000, 0)

    def test_autonomie_financiere_passif_zero(self) -> None:
        with pytest.raises(ValueError):
            ratio_autonomie_financiere(800_000, 0)

    def test_endettement_cp_zero(self) -> None:
        with pytest.raises(ValueError):
            ratio_endettement(400_000, 0)

    def test_capacite_remboursement_caf_zero(self) -> None:
        with pytest.raises(ValueError):
            capacite_remboursement(600_000, 0)

    def test_roe_cp_zero(self) -> None:
        with pytest.raises(ValueError):
            roe(120_000, 0)

    def test_roa_actif_zero(self) -> None:
        with pytest.raises(ValueError):
            roa(120_000, 0)

    def test_roce_capital_employe_zero(self) -> None:
        with pytest.raises(ValueError):
            roce(180_000, 0, 0)

    def test_marge_nette_ca_zero(self) -> None:
        with pytest.raises(ValueError):
            marge_nette(120_000, 0)

    def test_marge_ebitda_ca_zero(self) -> None:
        with pytest.raises(ValueError):
            marge_ebitda(250_000, 0)

    def test_rotation_stocks_stock_zero(self) -> None:
        with pytest.raises(ValueError):
            rotation_stocks(1_200_000, 0)

    def test_delai_clients_ca_zero(self) -> None:
        with pytest.raises(ValueError):
            delai_paiement_clients(200_000, 0)

    def test_delai_fournisseurs_achats_zero(self) -> None:
        with pytest.raises(ValueError):
            delai_paiement_fournisseurs(100_000, 0)

    def test_interprete_ratio_liquidite_bonne(self) -> None:
        r = interprete_ratio("liquidite_courante", 1.8)
        assert "Bonne" in r

    def test_interprete_ratio_liquidite_limite(self) -> None:
        r = interprete_ratio("liquidite_courante", 1.1)
        assert "limite" in r.lower() or "⚠" in r

    def test_interprete_ratio_liquidite_risque(self) -> None:
        r = interprete_ratio("liquidite_courante", 0.7)
        assert "Risque" in r or "✗" in r

    def test_interprete_ratio_autonomie_tres_autonome(self) -> None:
        r = interprete_ratio("autonomie_financiere", 0.6)
        assert "autonome" in r.lower() or "✓" in r

    def test_interprete_ratio_endettement_faible(self) -> None:
        r = interprete_ratio("endettement", 0.6)
        assert "Faible" in r or "✓" in r

    def test_interprete_ratio_roe_elevee(self) -> None:
        r = interprete_ratio("roe", 0.20)
        assert "élevée" in r.lower() or "✓" in r

    def test_interprete_ratio_inconnu(self) -> None:
        r = interprete_ratio("ratio_inexistant", 0.5)
        assert "ratio_inexistant" in r

    def test_tableau_ratios_cles_manquantes(self) -> None:
        """Tableau doit gérer les dicts vides sans erreur."""
        ratios = tableau_ratios({}, {})
        assert isinstance(ratios, list)

    def test_roce_positif(self) -> None:
        r = roce(180_000, 800_000, 400_000)
        assert abs(r - round(180_000 / 1_200_000, 4)) < 1e-9
