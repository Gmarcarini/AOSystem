import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ContactCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=8, max_length=40)
    email: EmailStr | None = None


class ContactOut(ContactCreate):
    id: uuid.UUID
    model_config = ConfigDict(from_attributes=True)


class ClientCreate(BaseModel):
    legal_name: str = Field(min_length=2, max_length=255)
    cnpj: str = Field(min_length=14, max_length=20)
    street: str = Field(min_length=2, max_length=255)
    number: str = Field(min_length=1, max_length=20)
    room: str | None = Field(default=None, max_length=50)
    district: str = Field(min_length=2, max_length=120)
    city: str = Field(min_length=2, max_length=120)
    state: str = Field(min_length=2, max_length=120)
    country: str = Field(min_length=2, max_length=120)
    zip_code: str = Field(min_length=5, max_length=20)
    email: EmailStr | None = None
    created_by: str = Field(min_length=2, max_length=120)
    contacts: list[ContactCreate] = Field(min_length=1)


class ClientOut(BaseModel):
    id: uuid.UUID
    code: str
    legal_name: str
    cnpj: str
    street: str
    number: str
    room: str | None
    district: str
    city: str
    state: str
    country: str
    zip_code: str
    email: str | None
    created_by: str
    created_at: datetime
    contacts: list[ContactOut]
    model_config = ConfigDict(from_attributes=True)

class ClientUpdate(BaseModel):
    legal_name: str = Field(min_length=2, max_length=255)
    cnpj: str = Field(min_length=14, max_length=20)
    street: str = Field(min_length=2, max_length=255)
    number: str = Field(min_length=1, max_length=20)
    room: str | None = Field(default=None, max_length=50)
    district: str = Field(min_length=2, max_length=120)
    city: str = Field(min_length=2, max_length=120)
    state: str = Field(min_length=2, max_length=120)
    country: str = Field(min_length=2, max_length=120)
    zip_code: str = Field(min_length=5, max_length=20)
    email: EmailStr | None = None
    contacts: list[ContactCreate] = Field(min_length=1) 