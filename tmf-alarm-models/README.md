# tmf-alarm-models

Pydantic models for TM Forum **TMF642 Alarm Management v5.0.1** alarm payloads and events, with
generated JSON Schema, a validation CLI and a conformance check against the official spec.

```bash
uv sync
mkdir -p spec && curl -sSfo spec/TMF642_Alarm_v5.0.1.oas.yaml \
  https://raw.githubusercontent.com/tmforum-apis/TMF642_AlarmManagement/main/TMF642_Alarm_v5.0.1.oas.yaml
uv run tmf642 validate AlarmCreate samples/alarm_create.json
uv run tmf642 export --out-dir schemas
uv run tmf642 compare spec/TMF642_Alarm_v5.0.1.oas.yaml
uv run pytest -q
```

Start with **[TUTORIAL.md](TUTORIAL.md)** for a step-by-step explanation.
