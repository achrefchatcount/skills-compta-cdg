"""Tests de conformité LME et seuils légaux."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.fr_finance.juridique import (  # noqa: E402
    INDEMNITE_FORFAITAIRE_RECOUVREMENT,
    audit_conformite_paiements,
    categorie_entreprise,
    penalites_retard,
    seuils_sociaux_applicables,
    verifier_delai_paiement,
)


class TestDelaiPaiementLME:
    def test_conforme_60_jours(self) -> None:
        res = verifier_delai_paiement("2024-01-01", "2024-03-01")
        assert res.conforme_lme is True

    def test_non_conforme_depassement(self) -> None:
        res = verifier_delai_paiement("2024-01-01", "2024-04-01")
        assert res.conforme_lme is False
        assert "NON CONFORME" in res.message

    def test_retard_detecte(self) -> None:
        res = verifier_delai_paiement(
            "2024-01-01", "2024-02-01", date_paiement="2024-02-20", montant_ht=10000.0
        )
        assert res.en_retard is True
        assert res.retard_jours == 19
        assert res.penalites_dues > 0

    def test_paye_a_temps_pas_retard(self) -> None:
        res = verifier_delai_paiement(
            "2024-01-01", "2024-02-29", date_paiement="2024-02-29"
        )
        assert res.en_retard is False
        assert res.penalites_dues == 0.0

    def test_indemnite_forfaitaire(self) -> None:
        res = verifier_delai_paiement(
            "2024-01-01", "2024-02-01", date_paiement="2024-02-10", montant_ht=5000.0
        )
        assert res.indemnite_recouvrement == INDEMNITE_FORFAITAIRE_RECOUVREMENT

    def test_secteur_alimentaire_30j(self) -> None:
        res = verifier_delai_paiement("2024-01-01", "2024-02-15", secteur="alimentaire")
        assert res.conforme_lme is False


class TestPenalitesRetard:
    def test_zero_jours_pas_penalite(self) -> None:
        res = penalites_retard(10000.0, 0)
        assert res["penalites"] == 0.0
        assert res["total_du"] == 0.0

    def test_penalite_calculee(self) -> None:
        res = penalites_retard(10000.0, 30)
        assert res["penalites"] > 0
        assert res["indemnite_forfaitaire"] == 40.0
        assert res["total_du"] == round(res["penalites"] + 40.0, 2)

    def test_jours_negatifs(self) -> None:
        res = penalites_retard(10000.0, -5)
        assert res["penalites"] == 0.0


class TestSeuilsSociaux:
    def test_moins_11_salaries(self) -> None:
        seuils = seuils_sociaux_applicables(8)
        franchis = [s for s in seuils if s["franchi"]]
        assert len(franchis) == 0

    def test_60_salaries_franchit_50(self) -> None:
        seuils = seuils_sociaux_applicables(60)
        franchis_seuils = [s["seuil"] for s in seuils if s["franchi"]]
        assert 50 in franchis_seuils

    def test_prochain_seuil_affiche(self) -> None:
        seuils = seuils_sociaux_applicables(15)
        prochains = [s for s in seuils if not s["franchi"]]
        assert len(prochains) == 1
        assert prochains[0]["seuil"] == 20


class TestCategorieEntreprise:
    def test_micro(self) -> None:
        assert categorie_entreprise(500_000, 200_000, 5) == "micro"

    def test_petite(self) -> None:
        assert categorie_entreprise(5_000_000, 2_000_000, 20) == "petite"

    def test_grande(self) -> None:
        assert categorie_entreprise(100_000_000, 50_000_000, 500) == "grande"

    def test_2_criteres_sur_3(self) -> None:
        # CA petite + bilan petite + salariés moyenne → petite (2/3 dans petite)
        cat = categorie_entreprise(10_000_000, 5_000_000, 300)
        assert cat in ("petite", "moyenne")


class TestAuditConformite:
    def test_audit_vide(self) -> None:
        res = audit_conformite_paiements([])
        assert res["nb_total"] == 0
        assert res["nb_retards"] == 0

    def test_audit_avec_retard(self) -> None:
        factures = [
            {"date_facture": "2024-01-01", "date_echeance": "2024-02-01",
             "date_paiement": "2024-02-15", "montant_ht": 5000.0, "reference": "F001"},
        ]
        res = audit_conformite_paiements(factures)
        assert res["nb_retards"] == 1
        assert res["total_penalites_estimees"] > 0
