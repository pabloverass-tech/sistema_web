from fastapi import FastAPI
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from app.api.routes.auth import auth_router
from app.api.routes.pedidos import pedidos_router
from app.core.config import get_settings


# =========================================================
# CONFIGURAÇÃO INICIAL
# =========================================================
settings = get_settings()


# =========================================================
# INSTÂNCIA DA APLICAÇÃO FASTAPI
# =========================================================
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Sistema de Pedidos - API em Produção"
)


# =========================================================
# REGISTRAR ROUTERS
# =========================================================
# Rotas de autenticação (login, registro, etc)
app.include_router(auth_router)

# Rotas de pedidos e itens de pedido
app.include_router(pedidos_router)


# =========================================================
# EXECUTAR A APLICAÇÃO
# =========================================================
# Para rodar em desenvolvimento:
# uvicorn app.main:app --reload

# Para rodar em produção:
# uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4