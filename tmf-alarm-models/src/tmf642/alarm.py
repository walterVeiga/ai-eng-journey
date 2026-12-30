"""The Alarm resource (TMF642 v5.0.1).

Two shapes of the same alarm:

    Alarm        what the API sends back / what events carry   -> only @type is required
    AlarmCreate  what a client POSTs to create a new alarm      -> 8 fields are required

TMF names them "Alarm" and "Alarm_FVO" (FVO = "For Value Object", the create payload).
"""

from pydantic import AwareDatetime, Field

from .base import Entity
from .enums import AckState, AlarmState, AlarmType, PerceivedSeverity, PlannedOutageIndicator
from .refs import AlarmedObjectRef, AlarmRef, Comment, CrossedThresholdInformation, RelatedPlace, ServiceRef


class Alarm(Entity):
    """An alarm as defined by ITU-T X.733: something is wrong with a managed object."""

    # --- what is wrong -------------------------------------------------------------
    state: AlarmState | None = Field(None, description="The alarm state during its life cycle")
    alarm_type: AlarmType | None = Field(None, description="Category of the alarm (X.733 8.1.1)")
    perceived_severity: PerceivedSeverity | None = Field(None, description="How serious the alarm is (X.733)")
    probable_cause: str | None = Field(None, description="Probable cause (X.733 / 3GPP TS 32.111-2 Annex B)")
    specific_problem: str | None = Field(None, description="More specific information about the alarm")
    alarm_details: str | None = Field(None, description="Further information on the alarm")
    proposed_repaired_actions: str | None = Field(None, description="Proposed repair actions, if known")

    # --- where it is wrong -----------------------------------------------------------
    alarmed_object_type: str | None = Field(None, description="Type (class) of the managed object")
    alarmed_object: AlarmedObjectRef | None = Field(None, description="The managed object with the problem")
    affected_service: list[ServiceRef] | None = Field(None, description="Services affected by the alarm")
    place: list[RelatedPlace] | None = Field(None, description="Places linked to the alarm")

    # --- who reported it ---------------------------------------------------------------
    external_alarm_id: str | None = Field(None, description="Identifier of the alarm in the source system")
    source_system_id: str | None = Field(None, description="Source system identity")
    reporting_system_id: str | None = Field(None, description="Reporting system identity")

    # --- when ----------------------------------------------------------------------------
    alarm_raised_time: AwareDatetime | None = Field(None, description="When the alarm occurred at its source")
    alarm_reporting_time: AwareDatetime | None = Field(None, description="When the owning OSS reported it")
    alarm_changed_time: AwareDatetime | None = Field(None, description="When the alarm was last changed")
    alarm_cleared_time: AwareDatetime | None = Field(None, description="When the alarm was cleared at source")

    # --- what people did about it ------------------------------------------------------
    ack_state: AckState | None = Field(None, description="Acknowledgement state")
    ack_system_id: str | None = Field(None, description="System that last changed ackState")
    ack_user_id: str | None = Field(None, description="User who last changed ackState")
    clear_system_id: str | None = Field(None, description="System where the clearing user is located")
    clear_user_id: str | None = Field(None, description="User who cleared the alarm")
    comment: list[Comment] | None = Field(None, description="Comments entered on the alarm")
    alarm_escalation: bool | None = Field(None, description="Whether the alarm has been escalated")

    # --- how it relates to other alarms and services -----------------------------------
    is_root_cause: bool | None = Field(None, description="Whether this alarm is a root cause alarm")
    parent_alarm: list[AlarmRef] | None = Field(None, description="Parent (root cause) alarms")
    correlated_alarm: list[AlarmRef] | None = Field(None, description="Alarms correlated to this one")
    service_affecting: bool | None = Field(None, description="Whether the alarm affects service")
    planned_outage_indicator: PlannedOutageIndicator | None = Field(
        None, description="Whether the managed object is in planned outage"
    )
    crossed_threshold_information: CrossedThresholdInformation | None = Field(
        None, description="Details of the threshold that was crossed"
    )


class AlarmCreate(Alarm):
    """The payload to create an alarm (TMF name: Alarm_FVO). Same fields, but these are required."""

    # No default value  ->  required. (@type is already required, inherited from Extensible.)
    state: AlarmState = Field(description="The alarm state during its life cycle")
    alarm_type: AlarmType = Field(description="Category of the alarm (X.733 8.1.1)")
    perceived_severity: PerceivedSeverity = Field(description="How serious the alarm is (X.733)")
    probable_cause: str = Field(description="Probable cause (X.733 / 3GPP TS 32.111-2 Annex B)")
    alarmed_object: AlarmedObjectRef = Field(description="The managed object with the problem")
    source_system_id: str = Field(description="Source system identity")
    alarm_raised_time: AwareDatetime = Field(description="When the alarm occurred at its source")
