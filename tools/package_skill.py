"""
Packager de skills : crée un fichier .skill (ZIP) autonome.

Inline les modules shared/fr_finance réellement utilisés dans le ZIP
pour que le skill soit utilisable sans le repo.

Usage :
    python tools/package_skill.py skills/controle-gestion-compta
    python tools/package_skill.py skills/controle-gestion-compta --output dist/
"""

from __future__ import annotations

import ast
import sys
import zipfile
from pathlib import Path


def trouver_imports_shared(chemin_script: Path) -> set[str]:
    """
    Parse un script Python et retourne les modules shared.fr_finance importés.

    Retourne un ensemble de noms de modules relatifs (ex: 'cleaning', 'metrics').
    """
    imports: set[str] = set()
    try:
        arbre = ast.parse(chemin_script.read_text(encoding="utf-8"))
    except SyntaxError:
        return imports

    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.ImportFrom):
            module = noeud.module or ""
            if module.startswith("shared.fr_finance"):
                parties = module.split(".")
                if len(parties) >= 3:
                    imports.add(parties[2])  # ex: "cleaning"
        elif isinstance(noeud, ast.Import):
            for alias in noeud.names:
                if alias.name.startswith("shared.fr_finance"):
                    parties = alias.name.split(".")
                    if len(parties) >= 3:
                        imports.add(parties[2])
    return imports


def packager_skill(chemin_skill: Path, dossier_sortie: Path | None = None) -> Path:
    """
    Crée un fichier <nom>.skill (ZIP) autonome.

    Args:
        chemin_skill: Chemin vers le dossier du skill.
        dossier_sortie: Dossier de destination (défaut : dist/ à la racine du repo).

    Returns:
        Chemin vers le fichier .skill créé.
    """
    racine = Path(__file__).resolve().parent.parent
    shared_dir = racine / "shared" / "fr_finance"

    if not chemin_skill.exists():
        raise FileNotFoundError(f"Dossier skill introuvable : {chemin_skill}")

    dossier_sortie = dossier_sortie or (racine / "dist")
    dossier_sortie.mkdir(parents=True, exist_ok=True)

    nom_skill = chemin_skill.name
    chemin_zip = dossier_sortie / f"{nom_skill}.skill"

    # Collecter les imports shared depuis tous les scripts
    imports_necessaires: set[str] = set()
    scripts_dir = chemin_skill / "scripts"
    if scripts_dir.exists():
        for script in scripts_dir.glob("*.py"):
            imports_necessaires |= trouver_imports_shared(script)

    with zipfile.ZipFile(chemin_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        # Contenu du skill
        for fichier in chemin_skill.rglob("*"):
            if fichier.is_file() and "__pycache__" not in str(fichier):
                arcname = fichier.relative_to(chemin_skill)
                zf.write(fichier, arcname)

        # Inline les modules shared nécessaires
        if imports_necessaires:
            zf.write(shared_dir / "__init__.py", "shared/fr_finance/__init__.py")
            for module in imports_necessaires:
                fichier_module = shared_dir / f"{module}.py"
                if fichier_module.exists():
                    zf.write(fichier_module, f"shared/fr_finance/{module}.py")

        # Manifeste
        manifeste = f"skill={nom_skill}\nmodules_shared={','.join(sorted(imports_necessaires))}\n"
        zf.writestr("MANIFEST.txt", manifeste)

    print(f"Skill packagé : {chemin_zip}")
    print(f"Modules shared inlinés : {sorted(imports_necessaires) or ['(aucun)']}")
    return chemin_zip


def main() -> None:
    """Point d'entrée CLI."""
    if len(sys.argv) < 2:
        print("Usage : python package_skill.py <chemin_skill> [--output <dossier>]")
        sys.exit(1)

    chemin_skill = Path(sys.argv[1])
    dossier_sortie = None

    if "--output" in sys.argv:
        idx = sys.argv.index("--output")
        if idx + 1 < len(sys.argv):
            dossier_sortie = Path(sys.argv[idx + 1])

    packager_skill(chemin_skill, dossier_sortie)


if __name__ == "__main__":
    main()
