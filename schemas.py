from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginIn(BaseModel):
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=1, max_length=128)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str
    model_config = ConfigDict(from_attributes=True)


class NewReq(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    kind: Literal["expense", "leave", "purchase"]
    amount: float = Field(default=0, ge=0, le=100000000)
    steps: list[str] = Field(min_length=1, max_length=8)


class Decision(BaseModel):
    action: Literal["approve", "reject"]
    note: str = Field(default="", max_length=1000)


class ReqOut(BaseModel):
    id: int
    title: str
    kind: str
    amount: float
    owner: str
    status: str
    step: int
    total_steps: int
