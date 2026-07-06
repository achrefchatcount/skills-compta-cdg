"""
Validateur de skills Claude.

Vérifie :
- Présence et validité du frontmatter YAML (name, description)
- Longueur du SKILL.md (≤ 500 lignes)
- Liens internes vers des fichiers existants

Usage :
    python tools/validate_skill.py skills/controle-gestion-compta
    python tools/validate_skill.py  # valide tous les skills
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

LONGUEUR_MAX = 500
_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---", re.DOTALL)
_LIEN_MD_RE = re.compile(r"\[.*?\]\(((?!https?://)[^)]+)\)")


def valider_skill(chemin_skill: Path) -> list[str]:
    """
    Valide un dossier skill. Retourne la liste des erreurs (vide = OK).
    """
    erreurs: list[str] = []
    skill_md = chemin_skill / "SKILL.md"

    if not skill_md.exists():
        return [f"{chemin_skill.name}: SKILL.md introuvable"]

    contenu = skill_md.read_text(encoding="utf-8")

    # Frontmatter YAML
    match = _FRONTMATTER_RE.match(contenu)
    if not match:
        erreurs.append(f"{chemin_skill.name}: SKILL.md n'a pas de frontmatter YAML valide")
    else:
        try:
            meta = yaml.safe_load(match.group(1))
        except yaml.YAMLError as e:
            erreurs.append(f"{chemin_skill.name}: frontmatter YAML invalide — {e}")
            meta = {}

        if not meta.get("name"):
            erreurs.append(f"{chemin_skill.name}: frontmatter manque 'name'")
        if not meta.get("description"):
            erreurs.append(f"{chemin_skill.name}: frontmatter manque 'description'")

    # Longueur
    nb_lignes = len(contenu.splitlines())
    if nb_lignes > LONGUEUR_MAX:
        erreurs.append(
            f"{chemin_skill.name}: SKILL.md trop long ({nb_lignes} lignes > {LONGUEUR_MAX})"
        )

    # Liens internes
    for lien in _LIEN_MD_RE.findall(contenu):
        cible = chemin_skill / lien
        if not cible.exists():
            erreurs.append(f"{chemin_skill.name}: lien brisé → {lien!r}")

    return erreurs


def main() -> None:
    """Point d'entrée CLI."""
    racine = Path(__file__).resolve().parent.parent

    if len(sys.argv) > 1:
        dossiers = [Path(sys.argv[1])]
    else:
        dossiers = sorted((racine / "skills").iterdir()) if (racine / "skills").exists() else []

    toutes_erreurs: list[str] = []
    for dossier in dossiers:
        if dossier.is_dir():
            erreurs = valider_skill(dossier)
            toutes_erreurs.extend(erreurs)
            statut = "✓" if not erreurs else "✗"
            print(f"  [{statut}] {dossier.name}")
            for e in erreurs:
                print(f"       → {e}")

    if toutes_erreurs:
        print(f"\n{len(toutes_erreurs)} erreur(s) trouvée(s).")
        sys.exit(1)
    else:
        print("\nTous les skills sont valides.")


if __name__ == "__main__":
    main()
