from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


# What the shop sends. Its fields are in camelCase; to_camel maps them
# to each model's snake_case names. strict refuses a value of the wrong
# type (lesson A1.10). A field the model does not name is left out. Read
# a response with model_validate_json(response.body()). Then a strict
# model still takes a date written as text.
class ShopModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, strict=True)


# What the suite sends. The suite builds it, so a field the model does
# not name is refused. The code uses the snake_case names, and
# model_dump(by_alias=True) writes the camelCase body the shop reads.
class ShopRequest(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        strict=True,
        extra="forbid",
        validate_by_name=True,
    )
