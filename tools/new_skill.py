"""
Scaffolder de skills : crée un nouveau dossier skill depuis le template.

Usage :
    python tools/new_skill.py tva-france
    python tools/new_skill.py immobilisations "Gestion des immobilisations (PCG)"
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates" / "skill_template"
SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"


def creer_skill(nom: str, description: str = "") -> Path:
    """
    Crée un nouveau dossier skill à partir du template.

    Args:
        nom: Identifiant kebab-case du skill (ex: tva-france).
        description: Description courte pour le frontmatter SKILL.md.

    Returns:
        Chemin vers le dossier créé.

    Raises:
        FileExistsError: Si le skill existe déjà.
    """
    chemin_cible = SKILLS_DIR / nom
    if chemin_cible.exists():
        raise FileExistsError(f"Le skill {nom!r} existe déjà : {chemin_cible}")

    shutil.copytree(TEMPLATE_DIR, chemin_cible)

    # Personnaliser le SKILL.md
    skill_md = chemin_cible / "SKILL.md"
    contenu = skill_md.read_text(encoding="utf-8")
    contenu = contenu.replace("{{NOM}}", nom)
    contenu = contenu.replace(
        "{{DESCRIPTION}}",
        description or f"Skill {nom} — à documenter.",
    )
    skill_md.write_text(contenu, encoding="utf-8")

    print(f"Skill créé : {chemin_cible}")
    print("Fichiers générés :")
    for f in sorted(chemin_cible.rglob("*")):
        if f.is_file():
            print(f"  {f.relative_to(chemin_cible)}")
    print(f"\nProchaine étape : éditer {chemin_cible}/SKILL.md")
    return chemin_cible


def main() -> None:
    """Point d'entrée CLI."""
    if len(sys.argv) < 2:
        print("Usage : python new_skill.py <nom-skill> [description]")
        sys.exit(1)

    nom = sys.argv[1]
    description = sys.argv[2] if len(sys.argv) > 2 else ""
    creer_skill(nom, description)


if __name__ == "__main__":
    main()
