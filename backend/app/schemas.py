from pydantic import BaseModel, EmailStr, Field
from typing import Optional
class RegisterInput(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
class LoginInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
class ProfileInput(BaseModel):
    name: str = Field(min_length=2, max_length=100)
class AnalyzeInput(BaseModel):
    repository_url: str = Field(min_length=8, max_length=500)
class CompareInput(BaseModel):
    repositories: list[str] = Field(min_length=2, max_length=5)
