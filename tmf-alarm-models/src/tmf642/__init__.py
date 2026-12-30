"""Pydantic models for TM Forum TMF642 Alarm Management v5.0.1 payloads."""

from .alarm import Alarm, AlarmCreate
from .events import AlarmCreateEvent, AlarmStateChangeEvent

# The models you can ask the CLI about, and the name TMF uses for each in the spec.
MODELS = {
    "AlarmCreate": (AlarmCreate, "Alarm_FVO"),
    "Alarm": (Alarm, "Alarm"),
    "AlarmCreateEvent": (AlarmCreateEvent, "AlarmCreateEvent"),
    "AlarmStateChangeEvent": (AlarmStateChangeEvent, "AlarmStateChangeEvent"),
}

__all__ = ["MODELS", "Alarm", "AlarmCreate", "AlarmCreateEvent", "AlarmStateChangeEvent"]
