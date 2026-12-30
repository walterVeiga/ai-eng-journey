"""Why Pydantic? The same alarm, handled three ways.

Run:  uv run python examples/why_pydantic.py
"""

import json
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ValidationError

# Two mistakes: "high" is not a severity, and "yesterday" is not a date-time.
bad = json.loads('{"severity": "high", "raised_time": "yesterday"}')
good = json.loads('{"severity": "major", "raised_time": "2019-07-03T03:32:17Z"}')

Severity = Literal["critical", "major", "minor", "warning", "indeterminate", "cleared"]


# --- 1. A plain dict: no rules at all ------------------------------------------------
print("1. dict       ->", bad["severity"], "accepted")
try:
    print(bad["raised_time"].year)
except AttributeError as exc:
    print("               ...crashes later, far from the cause:", exc)


# --- 2. A dataclass: types are written down, but never checked -----------------------
@dataclass
class AlarmDC:
    severity: Severity
    raised_time: datetime


alarm_dc = AlarmDC(**bad)
print("2. dataclass  ->", alarm_dc.severity, "accepted; raised_time is a", type(alarm_dc.raised_time).__name__)


# --- 3. A Pydantic model: the same type hints, now enforced ---------------------------
class Alarm(BaseModel):
    severity: Severity
    raised_time: datetime


try:
    Alarm.model_validate(bad)
except ValidationError as exc:
    print(f"3. pydantic   -> rejected at the door, {exc.error_count()} errors:")
    for e in exc.errors():
        print(f"     {e['loc'][0]}: {e['msg']}")

alarm = Alarm.model_validate(good)
print("   good input ->", alarm.severity, "| raised_time is a", type(alarm.raised_time).__name__,
      "| year:", alarm.raised_time.year)
print("   back to JSON:", alarm.model_dump_json())
print("   JSON Schema field names:", list(Alarm.model_json_schema()["properties"]))
