"""Small objects that an Alarm contains: references, comments and threshold details."""

from typing import Any

from pydantic import AwareDatetime, Field

from .base import EntityRef, Extensible, TMFModel


class AlarmedObjectRef(EntityRef):
    """Points to the managed object (a port, a power supply, a server...) that has the problem."""


class AlarmRef(EntityRef):
    """Points to another alarm (used for parent and correlated alarms)."""


class ServiceRef(EntityRef):
    """Points to a service affected by the alarm."""


class ThresholdRef(EntityRef):
    """Points to the threshold definition that was crossed."""


class Comment(Extensible):
    user_id: str | None = Field(None, description="The user commenting the alarm")
    system_id: str | None = Field(None, description="The system on which the client set the comment")
    time: AwareDatetime | None = Field(None, description="The time of the comment")
    comment: str | None = Field(None, description="The text of the comment")


class CrossedThresholdInformation(TMFModel):
    """Details of a threshold crossing, e.g. 'CPU went above 90%'. Not Extensible in the spec (no @type)."""

    threshold: ThresholdRef | None = None
    direction: str | None = Field(None, description="The threshold crossing direction: up or down")
    granularity: str | None = Field(None, description="How often the indicator is evaluated, e.g. 15 minutes")
    indicator_name: str | None = Field(None, description="Name of the indicator that crossed the threshold")
    indicator_unit: str | None = Field(None, description="Unit of the indicator")
    observed_value: str | None = Field(None, description="Value of the indicator that crossed the threshold")
    threshold_crossing_description: str | None = Field(None, description="Further information on the crossing")


class RelatedPlace(Extensible):
    """A place linked to the alarm. The nested Place is kept generic: modelling it is out of scope."""

    role: str | None = None
    related_place: dict[str, Any] | None = None
