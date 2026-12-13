from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


# What the shop sends. Its fields are in camelCase; to_camel maps them to
# the snake_case names of each model, and strict refuses a value of the
# wrong type instead of converting it (lesson A1.10). A field the model
# does not name is left out: the suite reads only what it names. Read a
# response with model_validate_json(response.body()): in JSON mode, a
# strict model still takes a date written as text, as JSON writes it.
class ShopModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, strict=True)


# What the suite sends. The suite builds it, so it is strict the other
# way too: a field the model does not name is refused. The code names
# each field in snake_case; model_dump(by_alias=True) writes the
# camelCase body the shop reads.
class ShopRequest(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        strict=True,
        extra="forbid",
        validate_by_name=True,
    )
