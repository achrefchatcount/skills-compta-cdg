"""Tests des outils de consolidation comptable."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.consolidation import (  # noqa: E402
    EntiteConsolidee,
    consolider_bilans,
    determiner_methode,
    ecart_acquisition,
    eliminer_operations_intragroupe,
    perimetre_vers_df,
)


class TestDeterminerMethode:
    def test_integration_globale(self) -> None:
        assert determiner_methode(0.80) == "integration_globale"

    def test_mise_en_equivalence(self) -> None:
        assert determiner_methode(0.35) == "mise_en_equivalence"

    def test_hors_perimetre(self) -> None:
        with pytest.raises(ValueError):
            determiner_methode(0.10)


class TestEcartAcquisition:
    def test_goodwill(self) -> None:
        res = ecart_acquisition(5_000_000.0, 4_200_000.0)
        assert res["ecart"] == 800_000.0
        assert res["type"] == "goodwill"

    def test_badwill(self) -> None:
        res = ecart_acquisition(1_000_000.0, 1_500_000.0)
        assert res["ecart"] == -500_000.0
        assert res["type"] == "badwill"

    def test_neutre(self) -> None:
        res = ecart_acquisition(1_000_000.0, 1_000_000.0)
        assert res["type"] == "neutre"


class TestEliminations:
    def test_separation_intra_externe(self) -> None:
        df = pd.DataFrame({
            "siren": ["123456789", "987654321", "111111111"],
            "montant": [1000.0, 2000.0, 3000.0],
        })
        entites = {"123456789", "987654321"}
        intra, externe = eliminer_operations_intragroupe(df, "siren", "montant", entites)
        assert len(intra) == 2
        assert len(externe) == 1
        assert externe["montant"].iloc[0] == 3000.0


class TestConsolidation:
    def test_integration_globale(self) -> None:
        bilans = [{"actifs": 1_000_000.0, "capitaux_propres": 400_000.0}]
        entites = [EntiteConsolidee("F", "123", 0.80, 0.80, "integration_globale")]
        consolide = consolider_bilans(bilans, entites)
        assert "actifs" in consolide
        assert consolide["interets_minoritaires"] == 80_000.0  # 400k × 20%

    def test_perimetre_vers_df(self) -> None:
        entites = [
            EntiteConsolidee("A", "123", 0.80, 0.80, "integration_globale"),
            EntiteConsolidee("B", "456", 0.35, 0.35, "mise_en_equivalence"),
        ]
        df = perimetre_vers_df(entites)
        assert len(df) == 2
        assert "methode" in df.columns
