"""Configuration pytest et fixtures partagées."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def csv_sale_mojibake(tmp_path: Path) -> Path:
    """CSV avec mojibake latin-1 typique des exports Sage."""
    contenu = "Num\tTiers\tMontant TTC\tDate\tDate Ech\xc3\xa9ance\n"
    contenu += "F001\tSoci\xc3\xa9t\xc3\xa9 Dupont\t1 234,56 \xe2\x82\xac\t15/03/2024\t30/04/2024\n"
    contenu += "F002\t\xc3\x89tablissements Martin\t850,00 \xe2\x82\xac\t20/03/2024\t20/03/2024\n"
    chemin = tmp_path / "export_sale.csv"
    chemin.write_bytes(contenu.encode("utf-8"))
    return chemin


@pytest.fixture
def csv_montants_fr(tmp_path: Path) -> Path:
    """CSV avec montants au format français (espaces, virgules, €)."""
    lignes = [
        "ref_client;raison_sociale;total_ttc;montant_paye;restant_ttc",
        "CLI001;Dupont SA;12 345,67 €;10 000,00 €;2 345,67 €",
        "CLI002;Martin SARL;5 678,90 €;5 678,90 €;0,00 €",
        "CLI003;Leblanc & Fils;890,00 €;0,00 €;890,00 €",
    ]
    chemin = tmp_path / "factures_fr.csv"
    chemin.write_text("\n".join(lignes), encoding="utf-8")
    return chemin


@pytest.fixture
def csv_dates_fr(tmp_path: Path) -> Path:
    """CSV avec dates au format JJ/MM/AAAA et colonne d'échéance."""
    lignes = [
        "facture;date_facture;date_echeance;montant",
        "F001;01/01/2024;31/01/2024;1000.00",
        "F002;15/02/2024;15/03/2024;2000.00",
        "F003;10/03/2024;10/04/2024;500.00",
    ]
    chemin = tmp_path / "dates_fr.csv"
    chemin.write_text("\n".join(lignes), encoding="utf-8")
    return chemin


@pytest.fixture
def df_factures_simple() -> pd.DataFrame:
    """DataFrame simple de factures pour les tests d'indicateurs."""
    return pd.DataFrame({
        "ref_client": ["CLI001", "CLI002", "CLI003", "CLI001", "CLI004", "CLI005", "CLI006"],
        "montant_ht": [1000.0, 2000.0, 500.0, 1500.0, 800.0, 1200.0, 600.0],
        "montant_ttc": [1200.0, 2400.0, 600.0, 1800.0, 960.0, 1440.0, 720.0],
        "cout_achat_ht": [750.0, 1500.0, 400.0, 1000.0, 600.0, 900.0, 450.0],
        "jours_retard": [0, 15, 45, 95, 0, 5, 70],
        "montant_paye": [1200.0, 2400.0, 0.0, 0.0, 960.0, 1440.0, 0.0],
        "restant_ttc": [0.0, 0.0, 600.0, 1800.0, 0.0, 0.0, 720.0],
    })


@pytest.fixture
def df_clients() -> pd.DataFrame:
    """DataFrame clients pour les tests de jointure (>= 5 valeurs uniques)."""
    return pd.DataFrame({
        "id_client": ["CLI001", "CLI002", "CLI003", "CLI004", "CLI005", "CLI006"],
        "raison_sociale": [
            "Dupont SA", "Martin SARL", "Leblanc & Fils",
            "Renard & Co", "Moreau SAS", "Leroy EURL",
        ],
        "siren": [
            "123456789", "987654321", "456789123",
            "321654987", "789123456", "654987321",
        ],
    })
