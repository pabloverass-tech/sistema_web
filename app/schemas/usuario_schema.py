
from typing import Optional

from pydantic import BaseModel, Field

class RegisterSchema(BaseModel):
    nome: str
    email: str
    password: str
    ativo: Optional[bool] = None
    admin: Optional[bool] = None
    perfil: Optional[str] = None    

    class Config:
        from_attributes = True

class LoginSchema(BaseModel):
    username: str
    password: str
    
    class Config:
        from_attributes = True

# class RefreshSchema(BaseModel):
#     refresh_token: str
    
#     class Config:
#         from_attributes = True
