import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

# Ajouter ici chaque couple (fichier YAML à vérifier, schéma JSON correspondant)
VALIDATIONS: list[tuple[str, str]] = [
    ("data/news.yaml", "schemas/news.schema.json"),
    ("data/sponsors.yaml", "schemas/sponsors.schema.json"),
    ("data/teams.yaml", "schemas/teams.schema.json"),
]


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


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

    for yaml_file, schema_file in VALIDATIONS:
        file_errors = validate_pair(Path(yaml_file), Path(schema_file))
        if file_errors:
            all_errors.extend(file_errors)
        else:
            print(f"[OK] {yaml_file} valide selon {schema_file}")

    if all_errors:
        print("\nÉchec de la validation :", file=sys.stderr)
        for message in all_errors:
            print(message, file=sys.stderr)
        return 1

    print("\nTous les fichiers YAML sont valides.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())