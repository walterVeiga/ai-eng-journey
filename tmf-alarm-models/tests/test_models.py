import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from tmf642 import MODELS, Alarm, AlarmCreate, AlarmCreateEvent, AlarmStateChangeEvent
from tmf642.enums import AlarmState, AlarmType, PerceivedSeverity
from tmf642.refs import AlarmedObjectRef

ROOT = Path(__file__).parent.parent
SPEC = ROOT / "spec" / "TMF642_Alarm_v5.0.1.oas.yaml"


def load(name: str) -> dict:
    return json.loads((ROOT / "samples" / name).read_text())


def error_fields(exc: ValidationError) -> set[str]:
    return {".".join(map(str, e["loc"])) for e in exc.errors()}


@pytest.mark.parametrize(
    "model, sample",
    [
        (AlarmCreate, "alarm_create.json"),
        (AlarmCreateEvent, "alarm_create_event.json"),
        (AlarmStateChangeEvent, "alarm_state_change_event.json"),
    ],
)
def test_valid_samples_round_trip(model, sample):
    parsed = model.model_validate(load(sample))
    again = model.model_validate(parsed.model_dump(mode="json", exclude_none=True))
    assert again == parsed


def test_invalid_sample_reports_each_mistake():
    with pytest.raises(ValidationError) as info:
        AlarmCreate.model_validate(load("alarm_create_invalid.json"))
    assert error_fields(info.value) == {"perceivedSeverity", "probableCause", "alarmRaisedTime", "alarmDetail"}


def test_spec_example_breaks_its_own_rules():
    with pytest.raises(ValidationError) as info:
        Alarm.model_validate(load("spec_ack_example_alarm.json"))
    assert error_fields(info.value) == {"alarmType", "ackTime"}


def test_python_names_and_json_names():
    alarm = AlarmCreate(
        type_="Alarm",
        state=AlarmState.RAISED,
        alarm_type=AlarmType.EQUIPMENT_ALARM,
        perceived_severity=PerceivedSeverity.MAJOR,
        probable_cause="powerSupplyFailure",
        alarmed_object=AlarmedObjectRef(type_="AlarmedObjectRef", id="95830731"),
        source_system_id="ems-1",
        alarm_raised_time="2019-07-03T03:32:17.843Z",
    )
    data = alarm.model_dump(mode="json", exclude_none=True)
    assert data["@type"] == "Alarm"
    assert data["perceivedSeverity"] == "major"
    assert data["alarmRaisedTime"] == "2019-07-03T03:32:17.843000Z"


def test_create_payload_requires_the_spec_fields():
    required = set(AlarmCreate.model_json_schema()["required"])
    assert required == {
        "@type", "state", "alarmType", "perceivedSeverity", "probableCause",
        "alarmedObject", "sourceSystemId", "alarmRaisedTime",
    }


@pytest.mark.skipif(not SPEC.exists(), reason="download the spec first (TUTORIAL.md, Part 0)")
def test_all_models_match_the_official_spec():
    from tmf642.spec_compare import Spec, compare_model

    spec = Spec(str(SPEC))
    for name, (model, tmf_name) in MODELS.items():
        for report in compare_model(name, model.model_json_schema(), spec, tmf_name):
            assert report.problems == [], f"{report.ours}: {report.problems}"
