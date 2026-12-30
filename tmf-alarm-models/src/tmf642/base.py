"""Base building blocks shared by every TM Forum Open API resource.

TMF schemas are built from small reusable pieces (TMF630 API design guidelines):

    Extensible   ->  @type, @baseType, @schemaLocation   ("what kind of thing am I?")
    Addressable  ->  id, href                            ("where can you find me?")
    Entity       =   Extensible + Addressable
    EntityRef    =   Entity + name, @referredType        ("a pointer to another thing")
"""

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class TMFModel(BaseModel):
    """Common settings for every model in this package."""

    model_config = ConfigDict(
        alias_generator=to_camel,  # python snake_case  <->  JSON camelCase
        validate_by_name=True,     # accept   alarm_type=...  in Python code
        validate_by_alias=True,    # accept   "alarmType": ... in JSON
        serialize_by_alias=True,   # output   "alarmType"  (the TMF name)
        extra="forbid",            # reject unknown fields: catches typos like "perceivedSeverty"
        field_title_generator=lambda name, info: info.alias or to_camel(name),  # title = TMF name
    )


class Extensible(TMFModel):
    type_: str = Field(alias="@type", description="When sub-classing, this defines the sub-class entity name")
    base_type: str | None = Field(None, alias="@baseType", description="When sub-classing, this defines the super-class")
    schema_location: str | None = Field(
        None, alias="@schemaLocation", description="A URI to a JSON-Schema file that defines additional attributes"
    )


class Entity(Extensible):
    id: str | None = Field(None, description="Unique identifier")
    href: str | None = Field(None, description="Hyperlink reference")


class EntityRef(Entity):
    id: str = Field(description="The identifier of the referred entity")  # required in a reference
    name: str | None = Field(None, description="Name of the referred entity")
    referred_type: str | None = Field(
        None, alias="@referredType", description="The actual type of the target instance"
    )
