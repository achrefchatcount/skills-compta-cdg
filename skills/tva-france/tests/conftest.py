"""Fixtures partagées pour les tests TVA."""
from __future__ import annotations

import pandas as pd
import pytest


@pytest.fixture
def df_ventes_simple() -> pd.DataFrame:
    return pd.DataFrame({
        "ref": ["V001","V002","V003","V004","V005"],
        "montant_ht": [1000.0, 500.0, 200.0, 300.0, 100.0],
        "taux_tva": ["normal","normal","reduit","intermediaire","normal"],
    })

@pytest.fixture
def df_achats_simple() -> pd.DataFrame:
    return pd.DataFrame({
        "ref": ["A001","A002","A003"],
        "montant_ht": [800.0, 400.0, 150.0],
    })
