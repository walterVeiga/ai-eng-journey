"""Fixed value lists from TMF642 v5.0.1 (which follow ITU-T X.733 / 3GPP TS 32.111-2).

Values are copied exactly from the spec, including its spelling and capitalisation.
"""

from enum import StrEnum


class PerceivedSeverity(StrEnum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    WARNING = "warning"
    INDETERMINATE = "indeterminate"
    CLEARED = "cleared"


class AlarmType(StrEnum):
    COMMUNICATIONS_ALARM = "communicationsAlarm"
    PROCESSING_ERROR_ALARM = "processingErrorAlarm"
    ENVIRONMENTAL_ALARM = "environmentalAlarm"
    QUALITY_OF_SERVICE_ALARM = "qualityOfServiceAlarm"
    EQUIPMENT_ALARM = "equipmentAlarm"
    INTEGRITY_VIOLATION = "integrityViolation"
    OPERATIONAL_VIOLATION = "operationalViolation"
    PHYSICAL_VIOLATION = "physicalViolation"
    # X.733 defines ONE type, "security service or mechanism violation".
    # TMF642 v5.0.1 lists it as two separate values. We follow the spec exactly.
    SECURITY_SERVICE = "securityService"
    MECHANISM_VIOLATION = "mechanismViolation"
    TIME_DOMAIN_VIOLATION = "timeDomainViolation"


class AlarmState(StrEnum):
    RAISED = "raised"
    UPDATED = "updated"
    CLEARED = "cleared"


class AckState(StrEnum):
    UNACKNOWLEDGED = "unacknowledged"
    ACKNOWLEDGED = "acknowledged"


class PlannedOutageIndicator(StrEnum):
    # Note the capital letters: unlike the other enums, the spec uses PascalCase here.
    IN_SERVICE = "InService"
    OUT_OF_SERVICE = "OutOfService"
