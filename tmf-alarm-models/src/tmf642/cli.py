"""tmf642 - generate JSON Schema for TMF642 alarm models, validate payloads, compare with the spec.

    uv run tmf642 schema AlarmCreate
    uv run tmf642 export --out-dir schemas
    uv run tmf642 validate AlarmCreate samples/alarm_create.json
    uv run tmf642 compare spec/TMF642_Alarm_v5.0.1.oas.yaml
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from pydantic import BaseModel, ValidationError

from . import MODELS
from .spec_compare import Spec, compare_model

JSON_SCHEMA_DIALECT = "https://json-schema.org/draft/2020-12/schema"


def json_schema(model: type[BaseModel]) -> dict[str, Any]:
    """The model's JSON Schema, with the dialect stated so other tools know how to read it."""
    return {"$schema": JSON_SCHEMA_DIALECT, **model.model_json_schema()}


# ------------------------------------------------------------------------- commands
def cmd_schema(args: argparse.Namespace) -> int:
    model, _ = MODELS[args.model]
    print(json.dumps(json_schema(model), indent=2))
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, (model, tmf_name) in MODELS.items():
        schema = json_schema(model)
        path = out_dir / f"{name}.schema.json"
        path.write_text(json.dumps(schema, indent=2) + "\n")
        print(f"  wrote {path}  ({len(schema['properties'])} properties, "
              f"{len(schema.get('required', []))} required, TMF name: {tmf_name})")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    model, _ = MODELS[args.model]
    try:
        payload = json.loads(Path(args.file).read_text())
    except FileNotFoundError:
        print(f"✗ file not found: {args.file}")
        return 2
    except json.JSONDecodeError as exc:
        print(f"✗ {args.file} is not valid JSON: {exc}")
        return 1

    if args.engine == "jsonschema":
        validator = Draft202012Validator(json_schema(model), format_checker=Draft202012Validator.FORMAT_CHECKER)
        errors = sorted(validator.iter_errors(payload), key=lambda e: list(map(str, e.path)))
        if not errors:
            print(f"✓ {args.file} is a valid {args.model} (checked with jsonschema)")
            return 0
        print(f"✗ {args.file} is NOT a valid {args.model}: {len(errors)} error(s) (checked with jsonschema)")
        for e in errors:
            location = ".".join(map(str, e.path)) or "(top level)"
            print(f"  - {location}: {e.message}")
        return 1

    try:
        alarm = model.model_validate(payload)
    except ValidationError as exc:
        print(f"✗ {args.file} is NOT a valid {args.model}: {exc.error_count()} error(s)")
        for e in exc.errors(include_url=False):
            location = ".".join(map(str, e["loc"])) or "(top level)"
            got = "" if e["type"] == "missing" else f"  [got: {e['input']!r}]"  # 'missing' has no value to show
            print(f"  - {location}: {e['msg']}{got}")
        return 1
    print(f"✓ {args.file} is a valid {args.model} ({len(alarm.model_fields_set)} top-level fields set)")
    if args.show:
        print(alarm.model_dump_json(indent=2, exclude_none=True))
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    if not Path(args.spec).exists():
        print(f"✗ spec file not found: {args.spec}  (download it first, see TUTORIAL.md Part 0)")
        return 2
    spec = Spec(args.spec)
    failed = False
    seen: set[str] = set()
    for name, (model, tmf_name) in MODELS.items():
        for report in compare_model(name, model.model_json_schema(), spec, tmf_name):
            if report.ours in seen:  # nested objects appear in several models; show each once
                continue
            seen.add(report.ours)
            status = "✗" if report.problems else "✓"
            label = report.ours if report.ours == report.spec else f"{report.ours} (spec: {report.spec})"
            print(f"{status} {label:<42} {report.properties:>2} properties, {report.required} required")
            for problem in report.problems:
                print(f"    ✗ {problem}")
            for note in report.simplified:
                print(f"    ~ simplified by design: {note}")
            failed = failed or bool(report.problems)
    print("\nAll models match the spec." if not failed else "\nDifferences found (see ✗ above).")
    print("Note: optional fields in our schema also accept null; the spec only gives the type.")
    return 1 if failed else 0


# ------------------------------------------------------------------------- argument parsing
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tmf642", description="TMF642 alarm models: JSON Schema and validation.")
    sub = parser.add_subparsers(dest="command", required=True)
    model_names = list(MODELS)

    p = sub.add_parser("schema", help="print the JSON Schema of one model")
    p.add_argument("model", choices=model_names)
    p.set_defaults(func=cmd_schema)

    p = sub.add_parser("export", help="write the JSON Schema of every model to files")
    p.add_argument("--out-dir", default="schemas", help="folder to write to (default: schemas)")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("validate", help="check a JSON payload file against a model")
    p.add_argument("model", choices=model_names)
    p.add_argument("file", help="path to a .json file")
    p.add_argument("--engine", choices=["pydantic", "jsonschema"], default="pydantic",
                   help="validate with the Pydantic model or with the generated JSON Schema (default: pydantic)")
    p.add_argument("--show", action="store_true", help="print the parsed payload (pydantic engine only)")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("compare", help="compare our schemas with the official TMF642 OpenAPI file")
    p.add_argument("spec", help="path to TMF642_Alarm_v5.0.1.oas.yaml")
    p.set_defaults(func=cmd_compare)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    sys.exit(args.func(args))
