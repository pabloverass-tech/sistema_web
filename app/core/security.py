from alembic.util import status
from fastapi import HTTPException
from passlib.context import CryptContext
from jose import ExpiredSignatureError, JWTError, jwt
from datetime import datetime, timedelta, timezone
from typing import Optional
from pydantic_settings import BaseSettings
from app.core.config import get_settings
from app.models.models import Usuario

# ==============================
# CONFIGURAÇÕES DE SEGURANÇA
# ==============================

settings = get_settings()

# configuração do algoritmo de hash da senha
pwd_context = CryptContext(
    schemes=[settings.password_hash_scheme],
    deprecated='auto',
    bcrypt__truncate_error=False,
)

bcrypt_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

# ==============================
# TOKEN (JWT)
# ==============================
def autenticar_usuario(email: str, password: str, session) -> Optional[Usuario]:

    usuario = session.query(Usuario).filter(Usuario.email == email).first()
    if not usuario:
        return False
    elif not verificar_senha(password, usuario.senha):
        return False
    return usuario

# ==============================
# TOKEN (JWT)
# ==============================

def create_access_token(subject: str, role: str, expires_minutes: int | None = None) -> str:
    """Cria JWT com usuário, perfil e expiração."""
    settings = get_settings()
    minutes = expires_minutes or settings.access_token_exp_minutes
    expire = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    payload = {'sub': subject, 'role': role, 'exp': expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str, refresh: bool = False) -> dict:
    """
    Decodifica e valida um JWT com tratamento de erros.
    """

    settings = get_settings()

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm]
        )

        user_id = payload.get("sub")
        role = payload.get("role")

        # ❌ token sem dados obrigatórios
        if not user_id or not role:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido (dados incompletos)"
            )

        # 🔁 gerar novo token (refresh)
        if refresh:
            new_token = create_access_token(
                subject=user_id,
                role=role
            )

            return {
                "sub": user_id,
                "role": role,
                "access_token": new_token
            }

        return {
            "sub": user_id,
            "role": role
        }

    # ⏰ token expirado
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expirado"
        )

    # ❌ token inválido (assinatura, formato, etc)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido"
        )

    # 💣 qualquer outro erro inesperado
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao validar token"
        )



# ---------------------------------------------------
# FUNÇÃO PARA CRIPTOGRAFAR SENHA
# ---------------------------------------------------
def hash_password(password: str) -> str:
    """Gera hash seguro para salvar senha no banco."""
    return pwd_context.hash(password)

# ---------------------------------------------------
# FUNÇÃO PARA VERIFICAR SENHA
# ---------------------------------------------------
def verificar_senha(senha: str, hash: str):
    """
    Verifica se a senha digitada
    corresponde ao hash salvo no banco
    """
    return pwd_context.verify(senha, hash)