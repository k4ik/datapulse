from pydantic import BaseModel, EmailStr, Field, ConfigDict


class ImportedUserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    age: int = Field(ge=1, le=120)


class ImportedUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    age: int