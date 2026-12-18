
from datetime import datetime

from pydantic import (
    BaseModel,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
    ConfigDict
)

class SourceMetadata(BaseModel):
    author: str
    website: HttpUrl | None = None
    tags: list[str] = Field(default_factory=list)


class SourceCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    url: HttpUrl
    description: str | None = Field(default=None, max_length=500)
    is_active: bool = True
    category: str = Field(min_length=2, max_length=50)
    metadata: SourceMetadata
    priority: int | None = Field(default=None, ge=1, le=5)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty or whitespace")

        return value

    @model_validator(mode="after")
    def validate_priority(self):
        if not self.is_active and self.priority is not None:
            raise ValueError(
                "Inactive sources cannot have a priority"
            )

        return self


class SourceUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=3,
        max_length=100,
    )
    url: HttpUrl | None = None
    description: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None
    category: str | None = Field(
        default=None,
        min_length=2,
        max_length=50,
    )
    metadata: SourceMetadata | None = None
    priority: int | None = Field(default=None, ge=1, le=5)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty or whitespace")

        return value



class SourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    url: HttpUrl
    description: str | None
    is_active: bool
    category: str

    metadata: SourceMetadata = Field(
        validation_alias="source_metadata"
    )

    priority: int | None
    created_at: datetime
