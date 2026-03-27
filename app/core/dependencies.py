from http.client import HTTPException

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.database.connection import SessionLocal
from app.models.models import Usuario
from fastapi import HTTPException

        
def pegar_sessao():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

settings = get_settings()

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def verificar_token(token: str = Depends(oauth2_scheme),session: Session = Depends(pegar_sessao)):
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm]
        )

        id_usuario = payload.get("sub")

    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido")

    usuario = session.query(Usuario).filter(Usuario.id == id_usuario).first()

    if not usuario:
        raise HTTPException(status_code=401, detail="Usuário não encontrado")

    return usuario