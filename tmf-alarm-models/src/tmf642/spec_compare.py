"""Compare the JSON Schema our Pydantic models generate with the official TMF642 OpenAPI file.

For every model (and every nested object that also exists in the spec) we check:
  1. property names   - same fields, none missing, none extra
  2. required fields  - same list
  3. field shapes     - string / boolean / date-time / enum / reference / array of ...
  4. enum values      - same allowed values, same spelling
"""

from dataclasses import dataclass, field
from typing import Any

import yaml

# Places where we deliberately kept the model simpler than the spec. They are reported, not failed.
KNOWN_SIMPLIFICATIONS = {
    ("RelatedPlace", "relatedPlace"): "nested Place kept as a generic object",
    ("AlarmCreateEvent", "relatedParty"): "parties kept as generic objects",
    ("AlarmCreateEvent", "analyticCharacteristic"): "characteristics kept as generic objects",
    ("AlarmStateChangeEvent", "relatedParty"): "parties kept as generic objects",
    ("AlarmStateChangeEvent", "analyticCharacteristic"): "characteristics kept as generic objects",
}


@dataclass
class Report:
    ours: str
    spec: str
    properties: int = 0
    required: int = 0
    problems: list[str] = field(default_factory=list)
    simplified: list[str] = field(default_factory=list)


class Spec:
    """Reads the OpenAPI file and resolves TMF's allOf inheritance into flat schemas."""

    def __init__(self, path: str):
        with open(path) as f:
            self.schemas: dict[str, Any] = yaml.safe_load(f)["components"]["schemas"]

    def flatten(self, name: str) -> tuple[dict[str, Any], set[str]]:
        schema = self.schemas[name]
        props: dict[str, Any] = {}
        required: set[str] = set()
        for part in schema.get("allOf", []) + [schema]:
            if "$ref" in part:  # inherit from a parent, e.g. Alarm -> Entity -> Extensible
                parent_props, parent_required = self.flatten(ref_name(part["$ref"]))
                props.update(parent_props)
                required |= parent_required
            else:
                props.update(part.get("properties", {}))
                required |= set(part.get("required", []))
        return props, required

    def shape(self, prop: dict[str, Any]) -> tuple[str, list[str] | None]:
        """Describe a spec property as e.g. 'string', 'enum', 'ref:Comment', 'array<ref:AlarmRef>'."""
        if "$ref" in prop:
            target = ref_name(prop["$ref"])
            if "enum" in self.schemas[target]:
                return "enum", self.schemas[target]["enum"]
            return "ref:" + target.removesuffix("_FVO"), None
        if "enum" in prop:
            return "enum", prop["enum"]
        if prop.get("type") == "array":
            inner, values = self.shape(prop["items"])
            return f"array<{inner}>", values
        return prop.get("type", "?") + (":" + prop["format"] if "format" in prop else ""), None


def ref_name(ref: str) -> str:
    return ref.rsplit("/", 1)[-1]


def our_shape(prop: dict[str, Any], defs: dict[str, Any]) -> tuple[str, list[str] | None]:
    """Same description for a property of our generated schema."""
    if "anyOf" in prop:  # optional fields are generated as anyOf: [<the type>, null]
        options = [p for p in prop["anyOf"] if p.get("type") != "null"]
        return our_shape(options[0], defs)
    if "$ref" in prop:
        target = ref_name(prop["$ref"])
        if "enum" in defs[target]:
            return "enum", defs[target]["enum"]
        return "ref:" + target, None
    if prop.get("type") == "array":
        inner, values = our_shape(prop["items"], defs)
        return f"array<{inner}>", values
    return prop.get("type", "?") + (":" + prop["format"] if "format" in prop else ""), None


def compare(ours_name: str, ours: dict[str, Any], defs: dict[str, Any], spec: Spec, spec_name: str) -> Report:
    spec_props, spec_required = spec.flatten(spec_name)
    our_props, our_required = ours.get("properties", {}), set(ours.get("required", []))
    report = Report(ours_name, spec_name, len(our_props), len(our_required))

    for name in sorted(spec_props.keys() - our_props.keys()):
        report.problems.append(f"missing property '{name}'")
    for name in sorted(our_props.keys() - spec_props.keys()):
        report.problems.append(f"extra property '{name}' (not in the spec)")
    if our_required != spec_required:
        report.problems.append(f"required differs: ours {sorted(our_required)} vs spec {sorted(spec_required)}")

    for name in sorted(spec_props.keys() & our_props.keys()):
        spec_kind, spec_values = spec.shape(spec_props[name])
        our_kind, our_values = our_shape(our_props[name], defs)
        if spec_kind != our_kind:
            reason = KNOWN_SIMPLIFICATIONS.get((ours_name, name))
            if reason:
                report.simplified.append(f"'{name}': {reason}")
            else:
                report.problems.append(f"'{name}' is {our_kind}, spec says {spec_kind}")
        elif spec_values != our_values:
            report.problems.append(f"'{name}' enum values differ: ours {our_values} vs spec {spec_values}")
    return report


def compare_model(ours_name: str, schema: dict[str, Any], spec: Spec, spec_name: str) -> list[Report]:
    """Compare a model and every nested object ($defs) that has the same name in the spec."""
    defs = schema.get("$defs", {})
    reports = [compare(ours_name, schema, defs, spec, spec_name)]
    for def_name, def_schema in defs.items():
        if def_name in spec.schemas and "properties" in def_schema:
            reports.append(compare(def_name, def_schema, defs, spec, def_name))
    return reports
