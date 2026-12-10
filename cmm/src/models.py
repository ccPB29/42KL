from pydantic import BaseModel


class Prompt(BaseModel):
    """Represent a user prompt."""

    prompt: str