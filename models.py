from pydantic import BaseModel
from typing import Optional

class UsuarioCreate(BaseModel):
    nome: str
    email: str
    senha: str

class UsuarioLogin(BaseModel):
    email: str
    senha: str

class TransacaoCreate(BaseModel):
    valor: float
    descricao: Optional[str] = None

class TransferenciaCreate(BaseModel):
    email_destinatario: str
    valor: float
    descricao: Optional[str] = None