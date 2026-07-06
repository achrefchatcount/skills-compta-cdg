"""
Nettoyage et normalisation des exports comptables français.

Gère : encodages sales, mojibake, montants texte FR, dates JJ/MM/AAAA,
colonnes dupliquées, jours de retard sur échéances.
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

# ── Constantes ──────────────────────────────────────────────────────────────

_ENCODAGES = ["utf-8", "utf-8-sig", "latin-1", "cp1252"]
_PATTERN_MONETAIRE = re.compile(r"^[\d\s\.,€%+\-]+$")
_PATTERN_ECHEANCE = re.compile(r"ch.ance", re.IGNORECASE)
_PATTERN_CLE_SQL = re.compile(r"[\s/\-\(\)']")
_SEUIL_MONETAIRE = 0.70
_SEUIL_DATE = 0.70
_ECHANTILLON = 30


# ── Lecture CSV ──────────────────────────────────────────────────────────────

def charger_csv(chemin: str | Path, **kwargs: Any) -> pd.DataFrame:
    """
    Charge un fichier CSV ou Excel en testant les encodages connus.

    Pour CSV : teste utf-8, utf-8-sig, latin-1, cp1252 dans l'ordre ;
    détecte le séparateur automatiquement.
    Pour Excel (.xlsx/.xls/.ods) : lit avec openpyxl.

    Args:
        chemin: Chemin vers le fichier à charger.
        **kwargs: Arguments supplémentaires transmis à pd.read_csv / pd.read_excel.

    Returns:
        DataFrame nettoyé (noms de colonnes sécurisés, mojibake corrigé,
        montants et dates normalisés, jours_retard ajoutés si applicable).

    Raises:
        ValueError: Si aucun encodage ne fonctionne ou si le format est inconnu.
    """
    chemin = Path(chemin)
    suffixe = chemin.suffix.lower()

    if suffixe in {".xlsx", ".xls", ".ods"}:
        df = pd.read_excel(chemin, **kwargs)
    elif suffixe in {".csv", ".txt", ""}:
        df = _lire_csv_avec_encodage(chemin, **kwargs)
    else:
        raise ValueError(f"Format non supporté : {suffixe!r}")

    df = corriger_mojibake(df)
    df = securiser_noms_colonnes(df)
    df = normaliser_montants(df)
    df = normaliser_dates(df)
    df = ajouter_jours_retard(df)
    return df


def _lire_csv_avec_encodage(chemin: Path, **kwargs: Any) -> pd.DataFrame:
    """Tente les encodages dans l'ordre jusqu'au premier succès."""
    dernieres_erreurs: list[Exception] = []
    for enc in _ENCODAGES:
        try:
            return pd.read_csv(
                chemin,
                encoding=enc,
                sep=None,
                engine="python",
                on_bad_lines="skip",
                **kwargs,
            )
        except (UnicodeDecodeError, Exception) as exc:
            dernieres_erreurs.append(exc)
    raise ValueError(
        f"Impossible de lire {chemin.name}. Encodages testés : {_ENCODAGES}. "
        f"Dernière erreur : {dernieres_erreurs[-1]}"
    )


# ── Helpers dtype (compatibilité pandas 2 et 3) ──────────────────────────────

def _colonnes_texte(df: pd.DataFrame) -> list[str]:
    """Retourne les noms de colonnes texte (object ou StringDtype, pandas 2 et 3)."""
    return [
        col for col in df.columns
        if _est_colonne_texte(df[col])
    ]


def _est_colonne_texte(serie: pd.Series) -> bool:
    """True si la série est de type texte (object ou StringDtype)."""
    return pd.api.types.is_object_dtype(serie) or pd.api.types.is_string_dtype(serie)


# ── Correction mojibake ──────────────────────────────────────────────────────

def corriger_mojibake(df: pd.DataFrame) -> pd.DataFrame:
    """
    Corrige les artefacts mojibake dans toutes les colonnes texte.

    Stratégie : tente encode("latin-1").decode("utf-8") ; conserve la valeur
    d'origine si une UnicodeError est levée.
    """
    df = df.copy()
    for col in _colonnes_texte(df):
        df[col] = df[col].apply(_corriger_cellule)
    return df


def _corriger_cellule(valeur: Any) -> Any:
    """Tente la re-décodage latin-1→utf-8 sur une cellule texte."""
    if not isinstance(valeur, str):
        return valeur
    try:
        return valeur.encode("latin-1").decode("utf-8")
    except (UnicodeDecodeError, UnicodeEncodeError):
        return valeur


# ── Normalisation des montants ───────────────────────────────────────────────

def normaliser_montants(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convertit en float les colonnes texte identifiées comme monétaires.

    Une colonne est monétaire si ≥70 % de ses 30 premières valeurs non-null
    matchent ^[\\d\\s\\.,€%+\\-]+$.
    """
    df = df.copy()
    for col in _colonnes_texte(df):
        if _est_colonne_monetaire(df[col]):
            df[col] = df[col].apply(_convertir_montant)
    return df


def _est_colonne_monetaire(serie: pd.Series) -> bool:
    """Retourne True si la colonne ressemble à des montants."""
    echantillon = serie.dropna().head(_ECHANTILLON)
    if len(echantillon) == 0:
        return False
    matches = echantillon.astype(str).apply(
        lambda v: bool(_PATTERN_MONETAIRE.match(v.strip()))
    )
    return matches.mean() >= _SEUIL_MONETAIRE


def _convertir_montant(valeur: Any) -> float | Any:
    """Convertit '1 234,56 €' → 1234.56 ; conserve NaN/None si invalide."""
    if pd.isna(valeur):
        return valeur
    try:
        nettoye = (
            str(valeur)
            .strip()
            .replace(" ", "")   # espace fine insécable
            .replace("\xa0", "")     # espace insécable
            .replace(" ", "")
            .replace("€", "")
            .replace("%", "")
            .replace(",", ".")
        )
        return float(nettoye) if nettoye else float("nan")
    except (ValueError, AttributeError):
        return valeur


# ── Normalisation des dates ──────────────────────────────────────────────────

def normaliser_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalise les colonnes dates en chaînes ISO YYYY-MM-DD.

    - Colonnes déjà datetime : converties directement.
    - Colonnes texte : tentative pd.to_datetime avec dayfirst=True sur un
      échantillon ; si ≥70 % réussissent, toute la colonne est convertie.
    """
    df = df.copy()
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.strftime("%Y-%m-%d")
        elif _est_colonne_texte(df[col]):
            df[col] = _tenter_conversion_date(df[col])
    return df


# Formats de dates à tester dans l'ordre (du plus spécifique au plus général)
_FORMATS_DATE = ["%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%Y-%m-%d", "mixed"]


def _tenter_conversion_date(serie: pd.Series) -> pd.Series:
    """Tente la conversion date sur un échantillon puis applique à toute la colonne."""
    echantillon = serie.dropna().head(_ECHANTILLON)
    if len(echantillon) == 0:
        return serie
    for fmt in _FORMATS_DATE:
        try:
            if fmt == "mixed":
                converties = pd.to_datetime(echantillon, format="mixed", dayfirst=True, errors="coerce")
            else:
                converties = pd.to_datetime(echantillon, format=fmt, errors="coerce")
            taux_reussite = converties.notna().mean()
            if taux_reussite >= _SEUIL_DATE:
                if fmt == "mixed":
                    toutes = pd.to_datetime(serie, format="mixed", dayfirst=True, errors="coerce")
                else:
                    toutes = pd.to_datetime(serie, format=fmt, errors="coerce")
                return toutes.dt.strftime("%Y-%m-%d").where(toutes.notna(), other=serie.astype(str))
        except Exception:
            continue
    return serie


# ── Jours de retard ──────────────────────────────────────────────────────────

def ajouter_jours_retard(df: pd.DataFrame, aujourd_hui: date | None = None) -> pd.DataFrame:
    """
    Ajoute la colonne `jours_retard` si une colonne d'échéance est détectée.

    Recherche une colonne dont le nom matche le pattern `ch.ance` (ex : échéance,
    echeance, date_echeance). Si trouvée, calcule :
        jours_retard = max(0, aujourd_hui − date_échéance)

    jours_retard = 0 signifie « pas encore échu », pas « payé ».
    """
    if aujourd_hui is None:
        aujourd_hui = date.today()

    col_echeance = _trouver_colonne_echeance(df)
    if col_echeance is None:
        return df

    df = df.copy()
    dates_ech = pd.to_datetime(df[col_echeance], format="mixed", dayfirst=True, errors="coerce")
    ref = pd.Timestamp(aujourd_hui)
    retard = (ref - dates_ech).dt.days.clip(lower=0)
    df["jours_retard"] = retard.fillna(0).astype(int)
    return df


def _trouver_colonne_echeance(df: pd.DataFrame) -> str | None:
    """Retourne le nom de la première colonne matchant le pattern d'échéance."""
    for col in df.columns:
        if _PATTERN_ECHEANCE.search(col):
            return col
    return None


# ── Noms de colonnes SQL-safe ────────────────────────────────────────────────

def securiser_noms_colonnes(df: pd.DataFrame) -> pd.DataFrame:
    """
    Rend les noms de colonnes compatibles avec SQLite.

    - Remplace espaces, /, -, (, ), ' par _.
    - Déduplique en insensible à la casse (Mois et mois → mois, mois_2).
    """
    nouveaux_noms: list[str] = []
    vus: dict[str, int] = {}

    for nom in df.columns:
        safe = _nettoyer_nom_colonne(str(nom))
        cle = safe.lower()
        if cle in vus:
            vus[cle] += 1
            safe = f"{safe}_{vus[cle]}"
        else:
            vus[cle] = 1
        nouveaux_noms.append(safe)

    df = df.copy()
    df.columns = pd.Index(nouveaux_noms)
    return df


def _nettoyer_nom_colonne(nom: str) -> str:
    """Remplace les caractères non SQL-safe par des underscores."""
    return re.sub(_PATTERN_CLE_SQL, "_", nom).strip("_") or "col"


# ── Résumé métier ────────────────────────────────────────────────────────────

def resume_metier(df: pd.DataFrame) -> dict[str, Any]:
    """
    Produit un résumé de haut niveau d'un DataFrame comptable.

    Retourne un dictionnaire avec :
    - nb_lignes, nb_tiers, periode_min, periode_max
    - total_facture, total_paye, total_impaye
    - nb_lignes_retard
    """
    resume: dict[str, Any] = {"nb_lignes": len(df)}

    # Détection du nombre de tiers/clients
    col_tiers = _trouver_colonne(df, [r"tiers", r"client", r"fournisseur", r"raison_sociale"])
    resume["nb_tiers"] = df[col_tiers].nunique() if col_tiers else None

    # Période
    col_date = _trouver_colonne(df, [r"date", r"periode", r"mois"])
    if col_date:
        dates = pd.to_datetime(df[col_date], errors="coerce")
        resume["periode_min"] = dates.min().strftime("%d/%m/%Y") if dates.notna().any() else None
        resume["periode_max"] = dates.max().strftime("%d/%m/%Y") if dates.notna().any() else None
    else:
        resume["periode_min"] = resume["periode_max"] = None

    # Montants
    col_ttc = _trouver_colonne(df, [r"total_ttc", r"montant_ttc", r"ttc"])
    col_paye = _trouver_colonne(df, [r"pay.*ttc", r"paye", r"regle"])
    col_impaye = _trouver_colonne(df, [r"restant_ttc", r"impaye", r"solde"])

    resume["total_facture"] = df[col_ttc].sum() if col_ttc else None
    resume["total_paye"] = df[col_paye].sum() if col_paye else None
    resume["total_impaye"] = df[col_impaye].sum() if col_impaye else None

    # Lignes en retard
    if "jours_retard" in df.columns:
        resume["nb_lignes_retard"] = int((df["jours_retard"] > 0).sum())
    else:
        resume["nb_lignes_retard"] = None

    return resume


def _trouver_colonne(df: pd.DataFrame, patterns: list[str]) -> str | None:
    """Retourne la première colonne dont le nom matche l'un des patterns."""
    for pat in patterns:
        regex = re.compile(pat, re.IGNORECASE)
        for col in df.columns:
            if regex.search(col):
                return col
    return None
