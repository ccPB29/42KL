from pydantic import BaseModel


class Prompt(BaseModel):
    """Represent a user prompt."""

    prompt: str

class TypeDefinition(BaseModel):
    """Represent a data type definition."""

    type: str

class FunctionDefinition(BaseModel):
    """Represent a function definition."""

    name: str
    description: str
    parameters: dict[str, TypeDefinition]
    returns: TypeDefinition