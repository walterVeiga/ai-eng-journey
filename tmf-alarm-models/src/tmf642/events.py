"""Notification envelopes (TMF642 v5.0.1).

When an alarm is created or changes state, the alarm system POSTs an event to every
subscriber ("listener"). The event is an envelope: metadata outside, the alarm inside.

    AlarmCreateEvent
    ├── eventId, eventType, eventTime, ...     <- envelope (Event)
    └── event
        └── alarm: Alarm                        <- payload
"""

from typing import Any

from pydantic import AwareDatetime, Field

from .alarm import Alarm
from .base import EntityRef, Extensible, TMFModel


class Event(Extensible):
    """Common envelope fields for every TMF event."""

    id: str | None = Field(None, description="Identifier of the event")
    href: str | None = Field(None, description="Reference of the event")
    event_id: str | None = Field(None, description="The identifier of the notification")
    event_time: AwareDatetime | None = Field(None, description="Time the event was generated")
    event_type: str | None = Field(None, description="The type of the notification, e.g. AlarmCreateEvent")
    correlation_id: str | None = Field(None, description="The correlation id for this event")
    domain: str | None = Field(None, description="The domain of the event")
    title: str | None = Field(None, description="The title of the event")
    description: str | None = Field(None, description="An explanation of the event")
    priority: str | None = Field(None, description="A priority")
    time_occurred: AwareDatetime | None = Field(None, description="The time the event occurred")
    source: EntityRef | None = Field(None, description="The entity that is the source of the event")
    reporting_system: EntityRef | None = Field(None, description="The system that reported the event")
    # Kept generic: modelling parties and characteristics is out of scope for this tutorial.
    related_party: list[dict[str, Any]] | None = None
    analytic_characteristic: list[dict[str, Any]] | None = None


class AlarmCreateEventPayload(TMFModel):
    """The 'event' part of an AlarmCreateEvent. Not Extensible in the spec (no @type)."""

    alarm: Alarm | None = Field(None, description="The alarm that was created")


class AlarmStateChangeEventPayload(TMFModel):
    """The 'event' part of an AlarmStateChangeEvent. Same content, separate name, as in the spec."""

    alarm: Alarm | None = Field(None, description="The alarm whose state changed")


class AlarmCreateEvent(Event):
    """Sent when a new alarm is created."""

    event: AlarmCreateEventPayload | None = None


class AlarmStateChangeEvent(Event):
    """Sent when an alarm changes state, e.g. raised -> cleared."""

    event: AlarmStateChangeEventPayload | None = None
