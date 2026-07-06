"""
Module partagé fr_finance — comptabilité et contrôle de gestion français.

Sous-modules :
- cleaning        : lecture CSV/Excel, correction mojibake, normalisation montants/dates/colonnes
- metrics         : marges, DSO, écarts budgétaires, SIG, formatage FR
- joins           : détection automatique de clés de jointure
- tva             : calculs TVA française, déclarations CA3
- immobilisations : amortissements linéaire/dégressif, VNC, cessions (PCG)
- tresorerie      : plan de trésorerie, rapprochement bancaire
- consolidation   : périmètre, goodwill, éliminations intra-groupe (CRC 99-02)
"""

from .analyse_financiere import (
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
    roce,
    roe,
    rotation_stocks,
    tableau_ratios,
)
from .budget import (
    LigneBudget,
    analyse_budget,
    budget_vers_df,
    kpi_dashboard,
    rolling_forecast,
)
from .cleaning import (
    ajouter_jours_retard,
    charger_csv,
    corriger_mojibake,
    normaliser_dates,
    normaliser_montants,
    resume_metier,
    securiser_noms_colonnes,
)
from .consolidation import (
    EntiteConsolidee,
    consolider_bilans,
    determiner_methode,
    ecart_acquisition,
    eliminer_operations_intragroupe,
    perimetre_vers_df,
)
from .immobilisations import (
    Immobilisation,
    calculer_tableau_amortissement,
    dotation_lineaire,
    plus_value_cession,
    tableau_immobilisations_vers_df,
    taux_degressif,
    taux_lineaire,
    valeur_nette_comptable,
)
from .joins import detecter_cles_jointure
from .juridique import (
    AlerteDelaiPaiement,
    audit_conformite_paiements,
    categorie_entreprise,
    penalites_retard,
    seuils_sociaux_applicables,
    verifier_delai_paiement,
)
from .metrics import (
    balance_agee,
    bfr,
    dso,
    ebe,
    ecart_budgetaire,
    fmt_eur,
    fmt_pct,
    marge_brute,
    marge_commerciale,
    taux_marge,
    taux_marque,
    valeur_ajoutee,
    verifier_coherence_paiements,
    verifier_marges,
)
from .paie import (
    PMSS_2024,
    SMIC_MENSUEL_2024,
    calculer_bulletin,
    charge_totale_annuelle,
    conges_payes,
)
from .rh import (
    Employe,
    absenteisme,
    cout_recrutement,
    effectifs_vers_df,
    masse_salariale,
    plan_formation_budget,
    taux_turnover,
)
from .tresorerie import (
    LignePlan,
    alertes_tresorerie,
    plan_tresorerie,
    rapprochement_bancaire,
    solde_previsionnel,
)
from .tva import (
    ca3_depuis_df,
    ca3_tva_deductible,
    ht_depuis_ttc,
    tva_a_declarer,
    tva_depuis_ht,
    tva_depuis_ttc,
    verifier_coherence_tva,
)

__all__ = [
    # cleaning
    "charger_csv",
    "corriger_mojibake",
    "normaliser_montants",
    "normaliser_dates",
    "ajouter_jours_retard",
    "securiser_noms_colonnes",
    "resume_metier",
    # metrics
    "marge_brute",
    "taux_marge",
    "taux_marque",
    "dso",
    "balance_agee",
    "ecart_budgetaire",
    "marge_commerciale",
    "valeur_ajoutee",
    "ebe",
    "bfr",
    "fmt_eur",
    "fmt_pct",
    "verifier_marges",
    "verifier_coherence_paiements",
    # joins
    "detecter_cles_jointure",
    # tva
    "tva_depuis_ht",
    "ht_depuis_ttc",
    "tva_depuis_ttc",
    "ca3_depuis_df",
    "ca3_tva_deductible",
    "tva_a_declarer",
    "verifier_coherence_tva",
    # immobilisations
    "Immobilisation",
    "taux_lineaire",
    "taux_degressif",
    "dotation_lineaire",
    "calculer_tableau_amortissement",
    "valeur_nette_comptable",
    "plus_value_cession",
    "tableau_immobilisations_vers_df",
    # tresorerie
    "LignePlan",
    "plan_tresorerie",
    "solde_previsionnel",
    "rapprochement_bancaire",
    "alertes_tresorerie",
    # consolidation
    "EntiteConsolidee",
    "determiner_methode",
    "ecart_acquisition",
    "eliminer_operations_intragroupe",
    "consolider_bilans",
    "perimetre_vers_df",
    # paie
    "calculer_bulletin",
    "conges_payes",
    "charge_totale_annuelle",
    "PMSS_2024",
    "SMIC_MENSUEL_2024",
    # analyse_financiere
    "ratio_liquidite_courante",
    "ratio_liquidite_rapide",
    "ratio_liquidite_immediate",
    "ratio_autonomie_financiere",
    "ratio_endettement",
    "capacite_remboursement",
    "roe",
    "roa",
    "roce",
    "marge_nette",
    "marge_ebitda",
    "rotation_stocks",
    "delai_paiement_clients",
    "delai_paiement_fournisseurs",
    "tableau_ratios",
    # rh
    "Employe",
    "masse_salariale",
    "taux_turnover",
    "cout_recrutement",
    "absenteisme",
    "plan_formation_budget",
    "effectifs_vers_df",
    # budget
    "LigneBudget",
    "analyse_budget",
    "rolling_forecast",
    "budget_vers_df",
    "kpi_dashboard",
    # juridique
    "AlerteDelaiPaiement",
    "verifier_delai_paiement",
    "penalites_retard",
    "seuils_sociaux_applicables",
    "categorie_entreprise",
    "audit_conformite_paiements",
]
