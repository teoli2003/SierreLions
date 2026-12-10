import glob
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

# Ajouter ici chaque couple (fichier(s) YAML à vérifier, schéma JSON correspondant).
# Les jokers (*, ?, [...]) sont acceptés, sans descente dans les sous-répertoires :
#   ("data/news/*.yaml", "schemas/news.schema.json")
# Les fichiers .md / .markdown sont lus via leur front-matter YAML (entre « --- »);
# tous les autres fichiers sont lus comme du YAML pur.
VALIDATIONS: list[tuple[str, str]] = [
    ("data/news.yaml", "schemas/news.schema.json"),
    ("data/sponsors.yaml", "schemas/sponsors.schema.json"),
    ("data/teams.yaml", "schemas/teams.schema.json"),
    ("data/teamsData/*.yaml", "schemas/teamSSH.schema.json"),
    ("content/equipes/*.md", "schemas/team-page.schema.json")
]

_GLOB_CHARS = frozenset("*?[")


def has_wildcard(pattern: str) -> bool:
    return any(c in _GLOB_CHARS for c in pattern)


def expand(pattern: str) -> list[Path]:
    """Développe un motif en liste de fichiers, triée, sans récursivité.

    - Sans joker : renvoie le chemin tel quel (l'existence est vérifiée plus tard).
    - Avec joker : renvoie les fichiers correspondants (les répertoires sont ignorés).
      Avec recursive=False, « ** » se comporte comme « * » (pas de descente).
    """
    if not has_wildcard(pattern):
        return [Path(pattern)]
    matches = (Path(m) for m in glob.glob(pattern, recursive=False))
    return sorted(p for p in matches if p.is_file())


MARKDOWN_SUFFIXES = {".md", ".markdown"}


class FrontMatterError(ValueError):
    """Front-matter absent ou mal délimité dans un fichier Markdown."""


def extract_front_matter(text: str) -> str:
    """Renvoie le texte YAML situé entre les délimiteurs « --- » d'un fichier Markdown.

    Le front-matter doit commencer à la toute première ligne par « --- » et se
    terminer par une ligne « --- » (ou « ... »).
    """
    lines = text.splitlines()
    if not lines or lines[0].rstrip() != "---":
        raise FrontMatterError("front-matter absent (la 1re ligne doit être « --- »)")
    for i in range(1, len(lines)):
        if lines[i].rstrip() in ("---", "..."):
            return "\n".join(lines[1:i])
    raise FrontMatterError("front-matter non refermé (ligne « --- » finale manquante)")


def load_yaml(path: Path):
    # utf-8-sig : tolère un éventuel BOM en tête de fichier
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() in MARKDOWN_SUFFIXES:
        text = extract_front_matter(text)
    return yaml.safe_load(text)


def load_json_schema(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def validate_pair(yaml_path: Path, schema_path: Path) -> list[str]:
    errors: list[str] = []

    if not yaml_path.exists():
        return [f"[ERREUR] Fichier YAML introuvable : {yaml_path}"]
    if not schema_path.exists():
        return [f"[ERREUR] Schéma JSON introuvable : {schema_path}"]

    try:
        data = load_yaml(yaml_path)
    except FrontMatterError as exc:
        return [f"[ERREUR] Front-matter invalide dans {yaml_path} : {exc}"]
    except yaml.YAMLError as exc:
        return [f"[ERREUR] Syntaxe YAML invalide dans {yaml_path} : {exc}"]

    try:
        schema = load_json_schema(schema_path)
    except json.JSONDecodeError as exc:
        return [f"[ERREUR] JSON invalide dans {schema_path} : {exc}"]

    validator = Draft202012Validator(schema)
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        location = ".".join(str(p) for p in err.path) or "<root>"
        errors.append(f"[ERREUR] {yaml_path} -> {location}: {err.message}")

    return errors


def main() -> int:
    all_errors: list[str] = []

    for yaml_pattern, schema_pattern in VALIDATIONS:
        yaml_paths = expand(yaml_pattern)
        schema_paths = expand(schema_pattern)

        if not yaml_paths:
            all_errors.append(
                f"[ERREUR] Aucun fichier ne correspond au motif : {yaml_pattern}"
            )
            continue
        if len(schema_paths) != 1:
            all_errors.append(
                f"[ERREUR] Le motif de schéma doit désigner exactement un fichier, "
                f"{len(schema_paths)} trouvé(s) pour : {schema_pattern}"
            )
            continue

        schema_path = schema_paths[0]
        for yaml_path in yaml_paths:
            file_errors = validate_pair(yaml_path, schema_path)
            if file_errors:
                all_errors.extend(file_errors)
            else:
                print(f"[OK] {yaml_path} valide selon {schema_path}")

    if all_errors:
        print("\nÉchec de la validation :", file=sys.stderr)
        for message in all_errors:
            print(message, file=sys.stderr)
        return 1

    print("\nTous les fichiers YAML sont valides.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
