"""Tests du pipeline de nettoyage des données comptables."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.cleaning import (  # noqa: E402
    ajouter_jours_retard,
    charger_csv,
    corriger_mojibake,
    normaliser_dates,
    normaliser_montants,
    resume_metier,
    securiser_noms_colonnes,
)


class TestCorrectionMojibake:
    def test_correction_basique(self) -> None:
        df = pd.DataFrame({"nom": ["SociÃ©tÃ© Dupont"]})
        resultat = corriger_mojibake(df)
        assert resultat["nom"][0] == "Société Dupont"

    def test_valeur_correcte_intacte(self) -> None:
        df = pd.DataFrame({"nom": ["Société Martin"]})
        resultat = corriger_mojibake(df)
        assert resultat["nom"][0] == "Société Martin"

    def test_valeur_numerique_intacte(self) -> None:
        df = pd.DataFrame({"montant": [1234.56]})
        resultat = corriger_mojibake(df)
        assert resultat["montant"][0] == 1234.56

    def test_none_intacte(self) -> None:
        df = pd.DataFrame({"nom": [None]})
        resultat = corriger_mojibake(df)
        assert pd.isna(resultat["nom"][0])


class TestNormalisationMontants:
    def test_montant_fr_standard(self) -> None:
        df = pd.DataFrame({"total_ttc": ["1 234,56 €", "850,00 €", "0,00 €"]})
        resultat = normaliser_montants(df)
        assert abs(resultat["total_ttc"][0] - 1234.56) < 0.001
        assert abs(resultat["total_ttc"][1] - 850.0) < 0.001
        assert abs(resultat["total_ttc"][2] - 0.0) < 0.001

    def test_colonne_texte_non_monetaire(self) -> None:
        df = pd.DataFrame({"raison_sociale": ["Dupont SA", "Martin SARL", "Leblanc & Fils"]})
        resultat = normaliser_montants(df)
        # La colonne texte ne doit pas être convertie en float
        assert not pd.api.types.is_float_dtype(resultat["raison_sociale"])

    def test_montant_negatif(self) -> None:
        df = pd.DataFrame({"avoir": ["-500,00 €", "-1 200,00 €"]})
        resultat = normaliser_montants(df)
        assert resultat["avoir"][0] == -500.0
        assert resultat["avoir"][1] == -1200.0

    def test_espace_insecable(self) -> None:
        df = pd.DataFrame({"montant": ["1\xa0234,56\xa0€"]})
        resultat = normaliser_montants(df)
        assert abs(resultat["montant"][0] - 1234.56) < 0.001


class TestNormalisationDates:
    def test_date_fr_vers_iso(self) -> None:
        df = pd.DataFrame({"date_facture": ["15/03/2024", "01/01/2024", "31/12/2023"]})
        resultat = normaliser_dates(df)
        assert resultat["date_facture"][0] == "2024-03-15"
        assert resultat["date_facture"][1] == "2024-01-01"
        assert resultat["date_facture"][2] == "2023-12-31"

    def test_colonne_texte_non_date(self) -> None:
        df = pd.DataFrame({"commentaire": ["Facture mensuelle", "Avoir partiel", "Solde dû"]})
        resultat = normaliser_dates(df)
        assert resultat["commentaire"][0] == "Facture mensuelle"


class TestAjouterJoursRetard:
    def test_calcul_retard(self) -> None:
        from datetime import date

        df = pd.DataFrame({"date_echeance": ["2020-01-01", "2099-12-31"]})
        resultat = ajouter_jours_retard(df, aujourd_hui=date(2024, 6, 1))
        assert "jours_retard" in resultat.columns
        assert resultat["jours_retard"][0] > 0  # date passée → retard
        assert resultat["jours_retard"][1] == 0  # date future → 0 (pas encore échu)

    def test_pas_de_colonne_echeance(self) -> None:
        df = pd.DataFrame({"date_facture": ["2024-01-01"], "montant": [1000.0]})
        resultat = ajouter_jours_retard(df)
        assert "jours_retard" not in resultat.columns

    def test_zero_ne_signifie_pas_paye(self) -> None:
        """jours_retard=0 signifie pas encore échu, pas payé."""
        from datetime import date

        df = pd.DataFrame({
            "date_echeance": ["2099-12-31"],
            "montant_impaye": [500.0],
        })
        resultat = ajouter_jours_retard(df, aujourd_hui=date(2024, 6, 1))
        assert resultat["jours_retard"][0] == 0
        assert resultat["montant_impaye"][0] == 500.0  # toujours impayé !


class TestSecuriserNoms:
    def test_espaces_remplaces(self) -> None:
        df = pd.DataFrame({"Montant TTC": [1.0], "Date Facture": ["2024-01-01"]})
        resultat = securiser_noms_colonnes(df)
        assert "Montant_TTC" in resultat.columns
        assert "Date_Facture" in resultat.columns

    def test_doublons_insensibles_casse(self) -> None:
        df = pd.DataFrame({"Mois": [1], "mois": [2]})
        resultat = securiser_noms_colonnes(df)
        colonnes = list(resultat.columns)
        assert len(colonnes) == 2
        assert len(set(c.lower() for c in colonnes)) == 2  # pas de vrai doublon

    def test_caracteres_speciaux(self) -> None:
        df = pd.DataFrame({"CA/HT": [1.0], "Dépôt (€)": [2.0]})
        resultat = securiser_noms_colonnes(df)
        for col in resultat.columns:
            assert "/" not in col
            assert "(" not in col
            assert ")" not in col


class TestChargerCSV:
    def test_chargement_csv_fr(self, csv_montants_fr: Path) -> None:
        df = charger_csv(csv_montants_fr)
        assert len(df) == 3
        assert "ref_client" in df.columns
        # Les montants doivent être convertis en float
        assert df["total_ttc"].dtype in [float, "float64"]

    def test_chargement_avec_dates(self, csv_dates_fr: Path) -> None:
        df = charger_csv(csv_dates_fr)
        assert "jours_retard" in df.columns  # colonne date_echeance détectée


class TestResumeMetier:
    def test_resume_basique(self, df_factures_simple: pd.DataFrame) -> None:
        df = df_factures_simple.copy()
        df.rename(columns={"montant_ttc": "total_ttc", "montant_paye": "montant_paye"}, inplace=True)
        res = resume_metier(df)
        assert res["nb_lignes"] == 7
        assert res["nb_tiers"] == 6  # 6 clients distincts (CLI001 apparaît 2 fois)
