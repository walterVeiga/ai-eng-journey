# Tutorial: Modelling TM Forum Alarms with Pydantic and JSON Schema

**Level:** beginner to intermediate Python · **Time:** about 65 minutes ·
**Files:** `src/tmf642/*.py`, `samples/*.json`, `tests/test_models.py`

Telecom networks raise thousands of **alarms** a day: a power supply runs low, a link goes down,
a CPU crosses 90%. To let different systems exchange those alarms, the industry body **TM Forum**
publishes a standard API, **TMF642 Alarm Management**. In this tutorial you'll turn that standard
into Python **Pydantic** models, generate a **JSON Schema** from them, use both to validate real
alarm payloads, and *prove* the models match the official spec.

---

## Learning objectives

By the end you'll be able to:

1. Explain what Pydantic is, what it's used for, and why it beats a plain `dict` or `@dataclass` for
   outside data.
2. Find the alarm payload definitions in a TM Forum OpenAPI file and read them.
3. Turn a JSON payload definition into Pydantic models: required vs optional fields, fixed value
   lists (enums), nested objects and inheritance.
4. Map JSON names (`alarmType`, `@type`) to Python names (`alarm_type`, `type_`) with aliases.
5. Generate a JSON Schema from the models, and use it outside Pydantic.
6. Validate payloads and **read** the validation errors.
7. Check automatically that your models still match the official standard.

## How this tutorial is organised

| Part | What you do |
|---|---|
| 0. Setup | Install, download the official spec, run the tests (5 min) |
| 1. Quick start | Validate an alarm and generate its schema (5 min) |
| 2. The command line | Learn the 4 commands and every argument |
| 3. Concepts, step by step | What Pydantic is (Step 0), then how the models are built (35 min) |
| 4. Reading the output | Interpret validation errors, schemas and the spec comparison |
| 5. Lab exercises | Predict, run, compare (15 min) |
| 6. Troubleshooting & glossary | Look things up when you need them |

> **Tip:** Don't skip the "✋ Check yourself" questions. Answers are at the end.

---

## Part 0 — Setup

**You need:** Python 3.12+ and [`uv`](https://docs.astral.sh/uv/). Run everything from the
`tmf-alarm-models/` folder at the repo root.

```bash
cd tmf-alarm-models
uv sync                                     # installs pydantic, jsonschema, pyyaml, pytest

mkdir -p spec                               # download the official TMF642 v5.0.1 spec (Apache 2.0)
curl -sSfo spec/TMF642_Alarm_v5.0.1.oas.yaml \
  https://raw.githubusercontent.com/tmforum-apis/TMF642_AlarmManagement/main/TMF642_Alarm_v5.0.1.oas.yaml

uv run pytest -q                            # check that everything works
```

Expected output of the last command:

```
........                                                                 [100%]
8 passed in 0.82s
```

The time will differ. If you skip the download, you'll see `7 passed, 1 skipped`: the test that
compares the models with the spec needs the file.

### What's in the folder

| Path | Role | Analogy |
|---|---|---|
| `spec/TMF642_Alarm_v5.0.1.oas.yaml` | The official TM Forum API definition (downloaded, not committed) | The law |
| `src/tmf642/base.py` | Shared building blocks: `@type`, `id`, `href`, references | Standard bricks |
| `src/tmf642/enums.py` | Fixed value lists: severity, alarm type, state… | A multiple-choice box on a form |
| `src/tmf642/refs.py` | Small objects inside an alarm: references, comments, thresholds | Attachments to a form |
| `src/tmf642/alarm.py` | The alarm itself: `Alarm` and `AlarmCreate` | The incident report form |
| `src/tmf642/events.py` | Notification envelopes: `AlarmCreateEvent`, `AlarmStateChangeEvent` | The envelope the form is posted in |
| `src/tmf642/spec_compare.py` | Compares our schema with the official spec | An auditor |
| `src/tmf642/cli.py` | The `tmf642` command | The front desk |
| `samples/*.json` | Example payloads, mostly copied word for word from the spec's examples | Filled-in forms |
| `examples/why_pydantic.py` | The same data handled with a `dict`, a `@dataclass` and Pydantic (Step 0) | A side-by-side test drive |
| `schemas/*.schema.json` | The generated JSON Schemas (the deliverable) | A blank form anyone can print |
| `tests/test_models.py` | Automated checks | A checklist |

---

## Part 1 — Quick start (see the goal first)

**1. Validate a real alarm.** This is the spec's own example of a request that creates an alarm:

```bash
uv run tmf642 validate AlarmCreate samples/alarm_create.json
```
```
✓ samples/alarm_create.json is a valid AlarmCreate (13 top-level fields set)
```

**2. Validate a broken one.** It's the same alarm with 4 deliberate mistakes:

```bash
uv run tmf642 validate AlarmCreate samples/alarm_create_invalid.json
```
```
✗ samples/alarm_create_invalid.json is NOT a valid AlarmCreate: 4 error(s)
  - perceivedSeverity: Input should be 'critical', 'major', 'minor', 'warning', 'indeterminate' or 'cleared'  [got: 'high']
  - probableCause: Field required
  - alarmRaisedTime: Input should have timezone info  [got: '2019-07-03T03:32:17']
  - alarmDetail: Extra inputs are not permitted  [got: 'voltage=204']
```

**3. Generate the JSON Schemas:**

```bash
uv run tmf642 export
```
```
  wrote schemas/AlarmCreate.schema.json  (36 properties, 8 required, TMF name: Alarm_FVO)
  wrote schemas/Alarm.schema.json  (36 properties, 1 required, TMF name: Alarm)
  wrote schemas/AlarmCreateEvent.schema.json  (19 properties, 1 required, TMF name: AlarmCreateEvent)
  wrote schemas/AlarmStateChangeEvent.schema.json  (19 properties, 1 required, TMF name: AlarmStateChangeEvent)
```

| Piece | Meaning |
|---|---|
| `uv run` | Run inside this project's virtual environment |
| `tmf642` | Our command. `pyproject.toml` declares it under `[project.scripts]` as `tmf642 = "tmf642.cli:main"`, meaning "run the `main` function in `src/tmf642/cli.py`". |
| `validate` / `export` | The *subcommand*: which job to do (Part 2) |

The rest of the tutorial explains how a few hundred lines of Python produce all of this, and how we
know it matches the standard.

---

## Part 2 — The command line, command by command

```
uv run tmf642 {schema,export,validate,compare} ...
```

The `MODEL` argument is always one of these four names:

| `MODEL` | What it is | TMF name in the spec |
|---|---|---|
| `AlarmCreate` | The body you POST to create an alarm. Strict: 8 required fields. | `Alarm_FVO` |
| `Alarm` | An alarm as the API returns it, or as carried inside events. Only `@type` is required. | `Alarm` |
| `AlarmCreateEvent` | Notification: "a new alarm was created" | `AlarmCreateEvent` |
| `AlarmStateChangeEvent` | Notification: "an alarm changed state" (e.g. cleared) | `AlarmStateChangeEvent` |

### `schema MODEL`: print one model's JSON Schema

| Argument | Default | Meaning | Example |
|---|---|---|---|
| `MODEL` | (required) | Which model | `uv run tmf642 schema Alarm` |

### `export`: write every model's schema to files

| Argument | Default | Meaning | Example |
|---|---|---|---|
| `--out-dir DIR` | `schemas` | Folder to write `<Model>.schema.json` files into (created if needed) | `--out-dir build/schemas` |

### `validate MODEL FILE`: check a JSON payload

| Argument | Default | Meaning | Example |
|---|---|---|---|
| `MODEL` | (required) | Which model to check against | `AlarmCreate` |
| `FILE` | (required) | Path to a `.json` file | `samples/alarm_create.json` |
| `--engine` | `pydantic` | `pydantic` checks with the Python model. `jsonschema` checks with the **generated JSON Schema** instead, as a non-Python system would. | `--engine jsonschema` |
| `--show` | off | Also print the payload as Pydantic understood it (pydantic engine only; ignored with `jsonschema`) | `--show` |

Exit code: `0` valid, `1` invalid or not JSON, `2` file not found. Exit codes let scripts and CI
pipelines react to the result.

### `compare SPEC`: check our models against the official standard

| Argument | Default | Meaning | Example |
|---|---|---|---|
| `SPEC` | (required) | Path to the downloaded TMF642 OpenAPI YAML | `spec/TMF642_Alarm_v5.0.1.oas.yaml` |

Exit code: `0` everything matches, `1` differences found, `2` spec file not found.

### Common recipes

```bash
uv run tmf642 validate AlarmCreate samples/alarm_create.json            # is this create request OK?
uv run tmf642 validate AlarmCreate samples/alarm_create.json --show     # ...and what did Pydantic read?
uv run tmf642 validate AlarmCreate samples/alarm_create_invalid.json --engine jsonschema
uv run tmf642 validate AlarmStateChangeEvent samples/alarm_state_change_event.json
uv run tmf642 schema AlarmCreate > alarm_create.schema.json             # one schema, to a file
uv run tmf642 compare spec/TMF642_Alarm_v5.0.1.oas.yaml                 # still matching the standard?
```

---

## Part 3 — Concepts, step by step

### Step 0 — What is Pydantic, and why use it?

**Pydantic** is a free, open-source Python **library** (an add-on you install, not part of Python
itself) for working with data that comes from outside your program: JSON from an API, a config
file, a message from another system. You describe what the data *should* look like as a Python class
with type hints, and Pydantic makes sure the data really looks like that.

This project uses Pydantic 2 (`uv sync` installed version 2.14). Its core is written in Rust,
so it's fast enough for high-volume traffic such as alarm streams.

**The problem it solves:** data from outside is just text. Nothing in plain Python stops a wrong
value from slipping in and crashing something much later, far from where it entered.

**Seeing it:** `examples/why_pydantic.py` handles the same small alarm three ways. The input has
**two mistakes**: `"high"` isn't a severity, and `"yesterday"` isn't a date-time.

```python
bad  = {"severity": "high",  "raised_time": "yesterday"}
good = {"severity": "major", "raised_time": "2019-07-03T03:32:17Z"}

# 1. plain dict  -> just use it
# 2. dataclass   -> @dataclass class AlarmDC:  severity: Severity;  raised_time: datetime
# 3. Pydantic    -> class Alarm(BaseModel):    severity: Severity;  raised_time: datetime
```

```bash
uv run python examples/why_pydantic.py
```
```
1. dict       -> high accepted
               ...crashes later, far from the cause: 'str' object has no attribute 'year'
2. dataclass  -> high accepted; raised_time is a str
3. pydantic   -> rejected at the door, 2 errors:
     severity: Input should be 'critical', 'major', 'minor', 'warning', 'indeterminate' or 'cleared'
     raised_time: Input should be a valid datetime or date, input is too short
   good input -> major | raised_time is a datetime | year: 2019
   back to JSON: {"severity":"major","raised_time":"2019-07-03T03:32:17Z"}
   JSON Schema field names: ['severity', 'raised_time']
```

| Approach | Wrong severity `"high"` | `"yesterday"` as a date | Good date string becomes… |
|---|---|---|---|
| plain `dict` | accepted | accepted, then **crashes later** on `.year` | still a string |
| `@dataclass` | accepted | accepted (type hints are **notes, not rules**) | still a string |
| Pydantic model | **rejected** | **rejected** | a real `datetime` |

> **Key idea:** a `@dataclass` and a Pydantic model can look almost identical. The difference is
> that Python **never checks** type hints at runtime, while Pydantic **enforces** them. Same
> annotations, opposite guarantees.

**The four jobs Pydantic does.** You'll meet all four in this tutorial:

| Job | Plain meaning | In the example above | Where this tutorial uses it |
|---|---|---|---|
| **Validate** | Check data against rules; list *every* problem | 2 errors reported at once | Step 2, Part 4.1 |
| **Convert** ("parse") | Turn text into real Python types | `"2019-…Z"` → `datetime`, so `.year` works | Step 7 |
| **Serialize** | Write the object back out as JSON | `model_dump_json()` | Step 3, Part 4.4 |
| **Describe** | Generate a JSON Schema from the class | `model_json_schema()` | Step 9 |

**Where you'll meet Pydantic in practice:**

| Where | What Pydantic does there |
|---|---|
| **FastAPI** (your `awesome-project`) | Checks every request body against a model, and builds the API docs from the models' JSON Schema |
| **Settings** (`pydantic-settings`) | Reads environment variables and config files into typed, validated settings |
| **AI / LLM code** | The Anthropic and OpenAI Python SDKs return Pydantic objects. To get structured output from an LLM, you describe the shape you want as a Pydantic model; its JSON Schema is sent to the model, and the reply is validated against it. |
| **Data pipelines** | Checks records at the boundary before they reach a database or a message queue |

**When *not* to use it:** for data your own code creates and already trusts, a plain `@dataclass`
is simpler and faster. Pydantic earns its place at the **boundary**, where outside data comes in.

### Step 1 — What is an alarm? The incident report form

**The problem:** a fault-management system receives alarms from dozens of vendors' equipment. If
every vendor uses its own format, every integration is custom work.

**The analogy:** think of an alarm as an **incident report form**. A standard form, used by everyone,
always has the same boxes: *what* is wrong, *where*, *who* reported it, *when*, and *what was done*.
TMF642 defines that form. Its alarm fields come from an older telecom standard, **ITU-T X.733**,
which is why you'll see "X.733" in the descriptions.

```
 ┌────────────────────── ALARM (TMF642) ──────────────────────┐
 │ WHAT    alarmType: environmentalAlarm                       │
 │         perceivedSeverity: minor   probableCause: rectifier…│
 │ WHERE   alarmedObject → resource 93051825 (a power supply)  │
 │ WHO     sourceSystemId: ems-1                               │
 │ WHEN    alarmRaisedTime: 2019-07-03T03:32:17.235Z           │
 │ STATE   state: raised   ackState: unacknowledged            │
 └─────────────────────────────────────────────────────────────┘
```

The code groups the 36 alarm fields exactly like this. Look for the `# --- what is wrong ---` comments
in `src/tmf642/alarm.py:21-66`.

**Where the definitions come from.** The spec is an *OpenAPI* file: a YAML document that describes
an HTTP API. The payload shapes live under `components → schemas`. TMF642 v5.0.1 has 91 schemas,
and this tutorial models the ones about the alarm itself and its two main events.

### Step 2 — Pydantic models: the form checker at the counter

**The problem:** Step 0 showed it in miniature. JSON arrives as plain text, and nothing stops
`"perceivedSeverity": "high"` or a missing field from flowing deep into your system, where it breaks
something far from the cause. Now we apply the fix to the real 36-field alarm.

**The analogy:** a Pydantic model is the **clerk at the counter** who checks every form *before* it's
accepted. Each box has a rule: "must be filled in", "must be one of these choices", "must be a date
with a timezone". The clerk either accepts the form or hands it back with a list of every problem.

```
  JSON text ──► model_validate() ──►  ✓ a Python object you can trust
                       │
                       └──►  ✗ ValidationError: a list of every problem, with its location
```

A field's **type** is its rule, and having **a default or not** decides whether it's required:

```python
probable_cause: str                      # no default   -> required
specific_problem: str | None = None      # default None -> optional
```

> **Key idea:** *optional* means "may be missing", not "unimportant". `specificProblem` is optional
> in the spec, but in practice it's often the most useful field for an engineer.

### Step 3 — Two names for every field: aliases

**The problem:** JSON uses `camelCase` and special names like `@type`. Python uses `snake_case`, and
`@type` isn't even a legal Python name.

**The analogy:** a person with a **passport name and a nickname**. The JSON name (alias) is the
passport name used at the border; the Python name is what you call it at home. Both refer to the same
person.

`src/tmf642/base.py:15-25`: every model inherits these settings:

```python
class TMFModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,  # python snake_case  <->  JSON camelCase
        validate_by_name=True,     # accept   alarm_type=...  in Python code
        validate_by_alias=True,    # accept   "alarmType": ... in JSON
        serialize_by_alias=True,   # output   "alarmType"  (the TMF name)
        extra="forbid",            # reject unknown fields: catches typos like "perceivedSeverty"
        field_title_generator=lambda name, info: info.alias or to_camel(name),  # title = TMF name
    )
```

| Setting | What it does | Without it |
|---|---|---|
| `alias_generator=to_camel` | Derives `alarmRaisedTime` from `alarm_raised_time` automatically | You'd write `alias=` on all ~80 fields |
| `validate_by_name` / `validate_by_alias` | Accept both names as input | Python code or JSON input would be rejected |
| `serialize_by_alias` | Output uses the TMF names | You'd send `alarm_type` to other systems, which breaks them |
| `extra="forbid"` | Unknown fields are errors | Typos are silently thrown away |
| `field_title_generator` | Schema titles show `alarmType` | Pydantic would invent titles like `Alarm Type` |

Names that start with `@` can't be generated, so they get an explicit alias, which always wins
(`base.py:29`):

```python
type_: str = Field(alias="@type", ...)      # Python: alarm.type_   JSON: "@type"
```

### Step 4 — Building blocks and inheritance: standard bricks

**The problem:** dozens of TMF objects share the same few fields (`@type`, `id`, `href`).

**The analogy:** **standard bricks**. TM Forum's API design guidelines define a few small bricks
(`Extensible`, `Addressable`, `Entity`, `EntityRef`), and every object is built from them. In the spec this is written as `allOf: [$ref: Entity, ...]`.
In Python it's plain class inheritance:

```
TMFModel                    shared settings (Step 3)
└── Extensible              @type (required), @baseType, @schemaLocation
    ├── Entity              + id, href
    │   ├── Alarm           + 31 alarm fields                → 36 properties
    │   │   └── AlarmCreate   same fields, 7 made required   → 8 required
    │   └── EntityRef       + name, @referredType; id becomes required
    │       ├── AlarmedObjectRef, AlarmRef, ServiceRef, ThresholdRef
    ├── Comment             + userId, systemId, time, comment
    └── Event               + eventId, eventTime, eventType, ...
```

**Reference vs value.** An `AlarmedObjectRef` doesn't contain the power supply; it *points to* it
(`id`, `href`), like writing an address on a form instead of carrying the house in. That's why `id`
is required in a reference (`base.py:42`) but optional in an `Entity`.

### Step 5 — Enums: the multiple-choice box

**The problem:** `perceivedSeverity` must be one of 6 words. A free-text box would accept `"high"`,
`"Major"` or `"crit"`.

**The analogy:** a **multiple-choice box** on the form: you tick one option and can't write your own.

`src/tmf642/enums.py:9-15`:

```python
class PerceivedSeverity(StrEnum):
    CRITICAL = "critical"
    MAJOR = "major"
    ...
```

`StrEnum` members *are* strings, so `PerceivedSeverity.MAJOR == "major"` is `True`. The generated
schema turns each enum into `"enum": ["critical", "major", ...]`.

We copied the values **exactly** from the spec, including two quirks worth knowing:

| Quirk | Where | Why it matters |
|---|---|---|
| X.733 has **one** type, "security service or mechanism violation", but TMF642 v5.0.1 lists **two** values: `securityService` and `mechanismViolation` | `enums.py:27-30` | Systems built on v4 or X.733 may send a value v5 doesn't list |
| `plannedOutageIndicator` uses `InService` / `OutOfService` (capital first letter); every other enum is camelCase | `enums.py:45-48` | Easy to type the wrong case, and enums are case-sensitive (Lab C) |

> **Key idea:** a model of a standard should follow the standard, quirks included. If you "fix" a
> value, your system stops talking to systems that follow the spec. Handle differences at the edge.

✋ **Check yourself 3:** A vendor's equipment sends `"alarmType": "Equipment Alarm"`. What happens,
and what should you change: the enum, or something else?

### Step 6 — Same alarm, two shapes: `Alarm` vs `AlarmCreate`

**The problem:** when you **create** an alarm, the form must be complete. But an event saying "a
comment was added to alarm 8675309" only needs the `id` and the new comment. The spec's own
`AlarmAttributeValueChangeEvent` example carries just `id`, `href`, `@type` and `comment`.

So the spec defines two shapes: `Alarm_FVO` (create, 8 required) and `Alarm` (only `@type`
required). FVO means "For Value Object".

```
                 Alarm (response / events)        AlarmCreate (POST body)
 @type                  required                        required
 state, alarmType,      optional                        required
 perceivedSeverity,
 probableCause,
 alarmedObject,
 sourceSystemId,
 alarmRaisedTime
 the other 28 fields    optional                        optional
```

We don't copy 36 fields twice. `AlarmCreate` **inherits** from `Alarm` and redeclares only the 7
fields without a default, which makes them required (`src/tmf642/alarm.py:69-79`):

```python
class AlarmCreate(Alarm):
    # No default value  ->  required. (@type is already required, inherited from Extensible.)
    state: AlarmState = Field(description="The alarm state during its life cycle")
    alarm_type: AlarmType = Field(description="Category of the alarm (X.733 8.1.1)")
    ...
    alarm_raised_time: AwareDatetime = Field(description="When the alarm occurred at its source")
```

The descriptions are repeated on purpose: redeclaring a field replaces it completely, so without
them those 7 fields would lose their description in the schema.

✋ **Check yourself 1:** A colleague says "`Alarm` is useless: only one required field, it accepts
almost anything." What would break if every model used the strict `AlarmCreate` rules?

### Step 7 — Dates and times: always with a timezone

**The problem:** `"2019-07-03T03:32:17"` with no timezone is ambiguous. If the equipment is in Tokyo
(UTC+9), 03:32 local time is **18:32 UTC on 2 July**: 9 hours and a calendar day away from what a
reader in London would assume. In fault management, wrong times break correlation ("which alarm
came first?").

The spec says these fields have `format: date-time`, which (RFC 3339) requires a timezone. Pydantic's
`AwareDatetime` enforces it:

```python
alarm_raised_time: AwareDatetime | None = Field(None, ...)     # alarm.py:42
```

```
"2019-07-03T03:32:17.235Z"   ✓  Z = UTC
"2019-07-03T04:32:17+01:00"  ✓  same instant, written with an offset
"2019-07-03T03:32:17"        ✗  "Input should have timezone info"
```

When Pydantic writes a date back out, it normalises it: `.235Z` becomes `.235000Z` (Part 4). It's the
same instant, but the text changes. Compare dates as dates, never as strings.

### Step 8 — Events: the envelope and the letter

**The problem:** systems don't poll each other for alarms. The alarm system *pushes* a notification
to each subscriber (a "listener") when something happens.

**The analogy:** an **envelope with a letter inside**. The envelope says who sent it, when, and what
kind of letter it is. The letter is the alarm.

```
AlarmCreateEvent                                  (src/tmf642/events.py)
├── @type, eventId, eventType, eventTime, ...     ← envelope   (class Event,          :20)
├── source, reportingSystem                       ← who sent it
└── event                                         ← AlarmCreateEventPayload           (:41)
    └── alarm: Alarm                              ← the letter (partial alarms allowed)
```

The two payload classes have identical content but separate names, because that's what the spec
does. Our comparison tool caught this: the first version used one shared class, and `compare`
reported `'event' is ref:AlarmEventPayload, spec says ref:AlarmCreateEventPayload`. Step 10 explains
the tool.

### Step 9 — Generating JSON Schema: a blank form anyone can print

**The problem:** the Pydantic models only help Python programs. A Java service, a Node.js listener, a
Kafka schema registry or an API gateway can't import them.

**The analogy:** **JSON Schema is the blank form**, printed so anyone can check a filled-in one
without our clerk. It's a language-neutral standard (draft 2020-12), and validators exist for almost
every language.

Pydantic generates it from the model in one call. We add `$schema`, so other tools know which
version of JSON Schema to read it as (`src/tmf642/cli.py:24-26`):

```python
def json_schema(model: type[BaseModel]) -> dict[str, Any]:
    return {"$schema": JSON_SCHEMA_DIALECT, **model.model_json_schema()}
```

What the generated `schemas/AlarmCreate.schema.json` contains:

| Key | Comes from | Example |
|---|---|---|
| `$schema` | our `json_schema()` | `https://json-schema.org/draft/2020-12/schema` |
| `title`, `description` | class name and docstring | `"AlarmCreate"` |
| `type`, `additionalProperties` | `BaseModel`, `extra="forbid"` | `"object"`, `false` |
| `properties` | the fields, by alias | `"alarmType": {"$ref": "#/$defs/AlarmType", ...}` |
| `required` | fields without defaults | 8 names |
| `$defs` | every nested model and enum, defined once and pointed to with `$ref` | `AlarmedObjectRef`, `PerceivedSeverity`, … |

An optional field looks like this. Note the `null`, which Part 4 warns about:

```json
"alarmDetails": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null,
                 "description": "Further information on the alarm", "title": "alarmDetails"}
```

> **Key idea:** the Pydantic model is the **source of truth**, and the `.schema.json` files are
> **generated** from it. Never edit a schema file by hand: change the model and run `export` again.

### Step 10 — Proving it matches the standard: the auditor

**The problem:** it's easy to *believe* the models match the spec. One typo in a field name or enum
value, and they quietly don't. You need a check you can re-run after every change.

**The analogy:** an **auditor** who puts our blank form next to the official one and lists every
difference.

`src/tmf642/spec_compare.py` does it in two steps:

1. **Flatten the spec** (`Spec.flatten`, `:42`). The spec builds `Alarm_FVO` from
   `allOf: [Entity, {...}]`, and `Entity` from `Extensible` and `Addressable`. The tool follows those
   `$ref` links and merges everything into one list of properties and required fields, the same
   flattening Python inheritance does for us.
2. **Compare four things** for every model, and for every nested object whose name also exists in
   the spec (`compare`, `:91`):

| Check | Catches |
|---|---|
| property names | missing or extra fields, typos in aliases |
| required list | a field that should be required but isn't, or the reverse |
| field shapes | `string` vs `boolean` vs `string:date-time` vs `enum` vs `ref:Comment` vs `array<…>` |
| enum values | a wrong, missing or misspelt allowed value |

Some differences are deliberate: places where we kept the model simpler than the spec. Those are
listed in `KNOWN_SIMPLIFICATIONS` (`:16`) and reported with `~` instead of failing. That way a
deliberate choice is written down, while an accident still fails.

The same check also runs as a test (`test_all_models_match_the_official_spec`), so `uv run pytest`
catches any drift.

✋ **Check yourself 2:** Why compare against the downloaded spec file instead of a list of field names
typed into the test?

---

## Part 4 — Reading the output

### 4.1 A validation error report

```
✗ samples/alarm_create_invalid.json is NOT a valid AlarmCreate: 4 error(s)        ← ①
  - perceivedSeverity: Input should be 'critical', 'major', ... or 'cleared'  [got: 'high']   ← ② ③ ④
  - probableCause: Field required
  - alarmRaisedTime: Input should have timezone info  [got: '2019-07-03T03:32:17']
  - alarmDetail: Extra inputs are not permitted  [got: 'voltage=204']
```

| # | How to read it | In this example |
|---|---|---|
| ① | **Headline**: which file, which model, how many problems. Pydantic reports **all** problems at once, not just the first. | 4 problems in one run |
| ② | **Location**: which field, in JSON names. A nested field shows a dotted path, e.g. `alarmedObject.id`, or `comment.0.time` for the first comment. | top-level fields |
| ③ | **Message**: what rule was broken | `Field required`: a required field is missing |
| ④ | **Got**: the value that was actually sent. Missing fields have no value, so there's no `[got: …]`. | `'high'` isn't a severity |

How to fix each one: use an allowed severity, add `probableCause`, add a timezone (`…17Z`), and
correct the field name to `alarmDetails`.

### 4.2 The same file, checked by the generated JSON Schema

```bash
uv run tmf642 validate AlarmCreate samples/alarm_create_invalid.json --engine jsonschema
```
```
✗ samples/alarm_create_invalid.json is NOT a valid AlarmCreate: 3 error(s) (checked with jsonschema)
  - (top level): Additional properties are not allowed ('alarmDetail' was unexpected)
  - (top level): 'probableCause' is a required property
  - perceivedSeverity: 'high' is not one of ['critical', 'major', 'minor', 'warning', 'indeterminate', 'cleared']
```

**3 errors, not 4.** The missing timezone wasn't caught. The schema does say
`"format": "date-time"`, but the Python `jsonschema` library only checks the `date-time` format
when the optional package `rfc3339-validator` is installed. Without it, the check is **skipped
silently**. Lab A shows the fix.

> ⚠️ **Watch out:** "the schema validated it" depends on **which validator, with which options**. In
> JSON Schema, `format` checks are optional for validators. Before trusting another team's
> validation, test it with a payload you *know* is wrong.

Note also that the location is `(top level)` for missing and extra fields. jsonschema reports where
the rule lives (on the object), while Pydantic reports the field name.

### 4.3 The spec comparison

```bash
uv run tmf642 compare spec/TMF642_Alarm_v5.0.1.oas.yaml
```
```
✓ AlarmCreate (spec: Alarm_FVO)              36 properties, 8 required        ← ①
✓ AlarmRef                                    7 properties, 2 required        ← ②
✓ AlarmedObjectRef                            7 properties, 2 required
✓ Comment                                     7 properties, 1 required
✓ CrossedThresholdInformation                 7 properties, 0 required
✓ RelatedPlace                                5 properties, 1 required
    ~ simplified by design: 'relatedPlace': nested Place kept as a generic object   ← ③
✓ ServiceRef                                  7 properties, 2 required
✓ ThresholdRef                                7 properties, 2 required
✓ Alarm                                      36 properties, 1 required
✓ AlarmCreateEvent                           19 properties, 1 required
    ~ simplified by design: 'analyticCharacteristic': characteristics kept as generic objects
    ~ simplified by design: 'relatedParty': parties kept as generic objects
✓ AlarmCreateEventPayload                     1 properties, 0 required
✓ EntityRef                                   7 properties, 2 required
✓ AlarmStateChangeEvent                      19 properties, 1 required
    ~ simplified by design: 'analyticCharacteristic': characteristics kept as generic objects
    ~ simplified by design: 'relatedParty': parties kept as generic objects
✓ AlarmStateChangeEventPayload                1 properties, 0 required

All models match the spec.                                                    ← ④
Note: optional fields in our schema also accept null; the spec only gives the type.   ← ⑤
```

| # | How to read it | In this example |
|---|---|---|
| ① | A top-level model, with its spec name when it differs | `AlarmCreate` is checked against `Alarm_FVO` |
| ② | A nested object found inside a model, checked once against the spec object of the same name | 10 nested objects; enums are checked inside the fields that use them |
| ③ | `~` is a **deliberate**, documented simplification. It's shown, but it doesn't fail the check. | 3 generic objects |
| ④ | The verdict. Exit code `0` (match) or `1` (differences, each listed with `✗`). | all match |
| ⑤ | A known difference the tool can't express as a field rule (see below) | |

> ⚠️ **Watch out (the `null` note):** Pydantic writes an optional field `str | None` as
> `anyOf: [string, null]`. So our schema, and our model, accept `"alarmDetails": null`. The TMF spec
> only says `type: string`, so a strict TMF validator would reject that same payload. If you need
> exact behaviour, see stretch goal 1.

### 4.4 `--show`: what Pydantic understood

```bash
uv run tmf642 validate AlarmCreate samples/alarm_create.json --show
```
```
✓ samples/alarm_create.json is a valid AlarmCreate (13 top-level fields set)
{
  "@type": "Alarm",
  "state": "raised",
  ...
  "alarmedObject": {
    "@type": "AlarmedObjectRef",
    "id": "93051825",
    "href": "/resourceInventoryManagement/v5/resource/93051825",
    "@referredType": "Resource"
  },
  ...
  "alarmRaisedTime": "2019-07-03T03:32:17.235000Z",
  "alarmReportingTime": "2019-07-03T03:32:17.552000Z"
}
```

Compare it with the input file: the **field order** now follows the model, and the **times** gained
three zeros (`.235Z` → `.235000Z`). The meaning is identical. JSON objects have no meaningful order,
and the time is the same instant.

### Quick interpretation guide

| You see… | It probably means… |
|---|---|
| `Field required` | A field without a default is missing. Check whether you meant `Alarm` (lenient) or `AlarmCreate` (strict). |
| `Input should be 'critical', …` | An enum value isn't in the list. Check spelling **and capital letters**. |
| `Extra inputs are not permitted` | A field name that isn't in the spec: often a typo, sometimes a vendor extension |
| `Input should have timezone info` | A date-time without `Z` or `+hh:mm` |
| jsonschema: `is not valid under any of the given schemas` | An optional field (`anyOf: [type, null]`) whose value matched neither option. Read it as "wrong value". |
| jsonschema reports fewer errors than Pydantic | Format checks (like `date-time`) aren't enabled in that validator |
| `compare`: `✗ missing property` / `extra property` | The model and the spec disagree on field names |
| `compare`: `enum values differ` | An enum value was changed or mistyped |

---

## Part 5 — Lab exercises: predict, run, compare

For each exercise, **write your prediction down first**, then run the command. Make scratch files
somewhere outside `samples/`, for example in `/tmp`.

### Exercise A — Two validators, one schema

```bash
uv run tmf642 validate AlarmCreate samples/alarm_create_invalid.json --engine jsonschema
uv run --with rfc3339-validator tmf642 validate AlarmCreate samples/alarm_create_invalid.json --engine jsonschema
```

`uv run --with PACKAGE` adds a package **for this one run only**, so `pyproject.toml` stays unchanged.

**Predict:** first command 3 errors, second command 4.
**Our result:** 3, then 4. The new line is `alarmRaisedTime: '2019-07-03T03:32:17' is not a 'date-time'`.
The schema didn't change; only the validator's abilities did.

### Exercise B — Same payload, two models

```bash
echo '{"@type": "Alarm", "id": "42"}' > /tmp/minimal.json
uv run tmf642 validate Alarm /tmp/minimal.json
uv run tmf642 validate AlarmCreate /tmp/minimal.json
```

**Predict:** `Alarm` requires only `@type`, so it passes. `AlarmCreate` requires 8 fields and the
file has 1 of them, so **8 − 1 = 7 errors**.
**Our result:** `✓ … valid Alarm (2 top-level fields set)`, then `7 error(s)`, all `Field required`.

### Exercise C — Capital letters matter

Copy `samples/alarm_create.json` to `/tmp/my_alarm.json`. Change `"minor"` to `"Critical"`, then
validate it with `AlarmCreate`. Then change it to `"critical"` and validate again.

**Predict:** first ✗ with 1 error, then ✓.
**Our result:** `perceivedSeverity: Input should be 'critical', … [got: 'Critical']`, then `✓`.

### Exercise D — The spec breaks its own rules

`samples/spec_ack_example_alarm.json` is copied **word for word** from the spec's own example of an
"acknowledge alarms" response.

```bash
uv run tmf642 validate Alarm samples/spec_ack_example_alarm.json
```

**Predict:** look at its `alarmType` and the fields it uses. How many errors?
**Our result:** 2 errors:
- `alarmType: … [got: 'Equipment Alarm']`. That's the v4-style human label, not the v5 enum value
  `equipmentAlarm`.
- `ackTime: Extra inputs are not permitted`. The example uses a field that the `Alarm` schema
  doesn't define.

Even official examples contain mistakes. That's exactly why we validate against the **schema**,
not against examples.

### Exercise E — Break the model, catch it

Open `src/tmf642/enums.py` and change `IN_SERVICE = "InService"` to `IN_SERVICE = "inService"`
(a "harmless" tidy-up). Then:

```bash
uv run tmf642 compare spec/TMF642_Alarm_v5.0.1.oas.yaml; echo "exit code: $?"
```

**Predict:** which models fail, and what's the exit code?
**Our result:** `AlarmCreate` and `Alarm` both fail with
`'plannedOutageIndicator' enum values differ: ours ['inService', 'OutOfService'] vs spec ['InService', 'OutOfService']`,
and the exit code is `1`. `uv run pytest -q` fails too. Now **undo your edit**
(`git checkout -- src/tmf642/enums.py`) and check that `compare` prints `All models match the spec.`

### Exercise F — Build an alarm in Python

Save this as `/tmp/demo.py` and run it with `uv run python /tmp/demo.py`:

```python
from tmf642 import AlarmCreate
from tmf642.enums import AlarmState, AlarmType, PerceivedSeverity
from tmf642.refs import AlarmedObjectRef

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
print(alarm.perceived_severity, "|", alarm.alarm_raised_time.year)
print(alarm.model_dump_json(indent=2, exclude_none=True))
```

**Predict:** the first line? Is `alarm_raised_time` still a string?
**Our result:**

```
major | 2019
{
  "@type": "Alarm",
  "state": "raised",
  "alarmType": "equipmentAlarm",
  "perceivedSeverity": "major",
  "probableCause": "powerSupplyFailure",
  "alarmedObject": {
    "@type": "AlarmedObjectRef",
    "id": "95830731"
  },
  "sourceSystemId": "ems-1",
  "alarmRaisedTime": "2019-07-03T03:32:17.843000Z"
}
```

You wrote Python names and got TMF names out (Step 3). The date string became a real `datetime`
(`.year` works), and `exclude_none=True` left out the 28 fields you didn't set.

### Stretch goals

1. **Exact `null` behaviour.** Subclass `pydantic.json_schema.GenerateJsonSchema` and override
   `nullable_schema` so optional fields are written as just their type. Pass it as
   `model_json_schema(schema_generator=...)`. Then ask: should the model reject `null` too?
2. **Model the task resources:** `AckAlarm` and `ClearAlarm`. Add them to `MODELS` and let `compare`
   tell you when they're right.
3. **A listener:** in a FastAPI app (see `../awesome-project`), add
   `POST /listener/alarmCreateEvent` that takes an `AlarmCreateEvent` body. FastAPI validates it
   with these models and publishes the schema in its OpenAPI docs.
4. **One endpoint for all events:** use a *discriminated union* on `eventType`, so one function
   receives either event type and Pydantic picks the right model.
5. **Vendor extensions:** TMF allows extra fields when `@schemaLocation` points to an extension
   schema. Design a subclass that accepts a specific vendor's extra fields, and explain why that's
   better than switching to `extra="allow"`.

---

## Part 6 — Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `error: Failed to spawn: tmf642` / `No such file or directory` | You're not in the project folder, so `uv` can't find the command | `cd tmf-alarm-models` |
| `✗ spec file not found: spec/… (download it first, …)` | The spec wasn't downloaded | Run the `curl` command in Part 0 |
| `7 passed, 1 skipped` from pytest | Same: the spec comparison test needs the file | Download the spec |
| `✗ file not found: samples/nope.json` | Wrong path to the payload | Check the path; it's relative to where you run the command |
| `✗ … is not valid JSON: Expecting property name enclosed in double quotes: line 1 column 19 (char 18)` | The file isn't valid JSON, e.g. a trailing comma (`{"@type": "Alarm",}`) | Fix the JSON at that position. JSON doesn't allow trailing commas or single quotes. |
| `error: argument model: invalid choice: 'Alarms' (choose from 'AlarmCreate', 'Alarm', 'AlarmCreateEvent', 'AlarmStateChangeEvent')` | Misspelt model name (names are case-sensitive) | Use one of the four names |
| `tmf642: error: the following arguments are required: command` | No subcommand given | Add `schema`, `export`, `validate` or `compare` |
| `--show` prints nothing extra | `--show` only works with the pydantic engine | Drop `--engine jsonschema` |
| jsonschema accepts a date without a timezone | `rfc3339-validator` isn't installed | Exercise A |
| Every vendor alarm fails on `alarmType` | The vendor sends labels (`Equipment Alarm`) or v4 values | Translate at the boundary (Check yourself 3); don't loosen the model |

---

## Glossary

| Term | Meaning |
|---|---|
| **TM Forum (TMF)** | An industry body that publishes standard APIs for telecom operators ("Open APIs") |
| **TMF642** | The Open API for Alarm Management. We use version 5.0.1. |
| **ITU-T X.733** | The older telecom standard that defines alarm fields like severity, type and probable cause |
| **OpenAPI** | A YAML/JSON format that describes an HTTP API: its endpoints and payload shapes |
| **Payload** | The data inside a request, response or event |
| **Pydantic** | A Python library that validates, converts, serializes and describes data, using classes with type hints |
| **Pydantic model** | A class that inherits from `pydantic.BaseModel`: a data shape whose type hints are enforced |
| **`@dataclass`** | Python's built-in way to write data classes; it stores values but **doesn't check** their types |
| **Type hint** | The `: str` / `: datetime` after a name. Plain Python treats it as documentation only. |
| **Validation** | Checking data against rules and accepting or rejecting it, with reasons |
| **Alias** | The external (JSON) name of a field, when it differs from the Python name |
| **Enum** | A fixed list of allowed values |
| **Required / optional** | A field that must be present / a field that may be missing |
| **FVO** | "For Value Object": TMF's name for the create payload (`Alarm_FVO`) |
| **Reference (`…Ref`)** | An object that points to another entity by `id`/`href` instead of containing it |
| **Event / listener** | A notification pushed when something changes / the endpoint that receives it |
| **JSON Schema** | A language-neutral standard for describing and validating JSON |
| **`$defs` / `$ref`** | Where a JSON Schema defines reusable pieces / how it points to them |
| **`allOf`** | "Must match all of these schemas": how OpenAPI expresses inheritance |
| **Conformance** | Matching a standard exactly |

---

## Answers to "Check yourself"

1. **Events and responses would break.** The spec allows partial alarms: an
   `AlarmAttributeValueChangeEvent` may carry only `id`, `href`, `@type` and the changed field. Strict
   rules would reject those valid notifications. Use the strictness that fits the situation: strict
   for creating, lenient for describing an alarm that already exists.
2. **Because a typed list can be wrong in the same way as the model.** If you misread the spec once,
   you'd copy the same mistake into both the model and the test, and the test would pass. Comparing
   against the official file uses an **independent** source. When TM Forum publishes a new version,
   you download it and the comparison shows exactly what changed.
3. Validation rejects it, which is correct. Don't add `"Equipment Alarm"` to the
   enum. Put a small **translation step** at the boundary: a mapping table from vendor labels to TMF
   values, applied before validation. Log anything you can't map. The model stays faithful to the
   standard, and each vendor's quirks live in one visible place.
