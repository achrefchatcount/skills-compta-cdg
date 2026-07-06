"""Tests de la détection automatique de clés de jointure."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.joins import (  # noqa: E402
    CandidatJointure,
    detecter_cles_jointure,
    rapport_jointure,
)


class TestDetectionCles:
    def test_cle_evidente(self, df_factures_simple, df_clients) -> None:
        candidats = detecter_cles_jointure(df_factures_simple, df_clients)
        assert len(candidats) > 0
        # ref_client ↔ id_client doit être trouvé
        cles_trouvees = {(c.col_gauche, c.col_droite) for c in candidats}
        assert ("ref_client", "id_client") in cles_trouvees

    def test_boost_cle_metier(self, df_factures_simple, df_clients) -> None:
        """Les colonnes nommées id_* doivent remonter en tête."""
        candidats = detecter_cles_jointure(df_factures_simple, df_clients)
        premier = candidats[0]
        assert premier.est_cle_metier  # id_client est une clé métier

    def test_aucune_cle_retourne_liste_vide(self) -> None:
        df_a = pd.DataFrame({"colonne_a": list(range(20))})
        df_b = pd.DataFrame({"colonne_b": list(range(100, 120))})
        candidats = detecter_cles_jointure(df_a, df_b)
        assert candidats == []

    def test_max_5_candidats(self) -> None:
        """Le résultat ne dépasse jamais 5 candidats."""
        # Construire deux DataFrames avec beaucoup de colonnes corrélées
        data = {f"col_{i}": [str(j) for j in range(20)] for i in range(10)}
        df_a = pd.DataFrame(data)
        df_b = pd.DataFrame(data)
        candidats = detecter_cles_jointure(df_a, df_b)
        assert len(candidats) <= 5

    def test_cardinalite_trop_faible_ignoree(self) -> None:
        """Colonnes avec < 5 valeurs uniques ne doivent pas être candidates."""
        df_a = pd.DataFrame({
            "statut": ["payé", "impayé", "payé", "payé", "payé", "payé"],
            "id_facture": ["F001", "F002", "F003", "F004", "F005", "F006"],
        })
        df_b = pd.DataFrame({
            "statut": ["payé", "impayé", "payé", "payé", "payé", "payé"],
            "id_client": ["C001", "C002", "C003", "C004", "C005", "C006"],
        })
        candidats = detecter_cles_jointure(df_a, df_b)
        # statut a cardinalité 2 → ignoré
        for c in candidats:
            assert c.col_gauche != "statut"
            assert c.col_droite != "statut"


class TestRapportJointure:
    def test_jointure_simple(self, df_factures_simple, df_clients) -> None:
        candidat = CandidatJointure(
            col_gauche="ref_client",
            col_droite="id_client",
            ratio=1.0,
            taille_intersection=6,
            est_cle_metier=True,
        )
        rapport = rapport_jointure(df_factures_simple, df_clients, candidat)
        assert rapport["nb_lignes_avant_g"] == 7
        assert rapport["nb_lignes_avant_d"] == 6
        assert rapport["nb_lignes_apres"] == 7  # jointure inner, CLI001 × 2
        assert rapport["alerte_cartesien"] == ""  # pas de produit cartésien

    def test_alerte_produit_cartesien(self) -> None:
        """Doit alerter si le résultat gonfle artificiellement."""
        df_a = pd.DataFrame({"id": ["A"] * 10})
        df_b = pd.DataFrame({"id": ["A"] * 10})
        candidat = CandidatJointure(
            col_gauche="id",
            col_droite="id",
            ratio=1.0,
            taille_intersection=1,
            est_cle_metier=True,
        )
        rapport = rapport_jointure(df_a, df_b, candidat)
        assert rapport["nb_lignes_apres"] == 100  # 10 × 10
        assert "ALERTE" in rapport["alerte_cartesien"]
