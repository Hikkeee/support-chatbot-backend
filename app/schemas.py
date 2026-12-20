from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator

class Credentials(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r'^[a-zA-Z0-9_]+$')
    password: str = Field(min_length=8, max_length=128)

class UserOut(BaseModel):
    id: int
    username: str
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'

class SessionOut(BaseModel):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ChatRequest(BaseModel):
    session_id: int = Field(gt=0)
    text: str = Field(min_length=1, max_length=1000)
    @field_validator('text')
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError('Сообщение не может быть пустым')
        return value

class ChatResponse(BaseModel):
    reply: str

class MessageOut(BaseModel):
    id: int
    sender: str
    text: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
