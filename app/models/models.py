import uuid
import enum

from sqlalchemy import Column, ForeignKey, Integer, Numeric, String, Boolean, Enum, DateTime, func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID

from app.database.connection import BaseModel


# ================= ENUM =================

class StatusPedido(enum.Enum):
    PENDENTE = "pendente"
    CANCELADO = "cancelado"
    FINALIZADO = "finalizado"


class PerfilEnum(enum.Enum):
    ADMIN = "admin"
    COORDENADOR = "coordenador"
    FINANCEIRO = "financeiro"
    INSTRUTOR = "instrutor"
    ALUNO = "aluno"


# ================= USUARIO =================

class Usuario(BaseModel):
    __tablename__ = "usuarios"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    nome = Column(String, nullable=False)
    email = Column(String(150), nullable=False, unique=True, index=True)
    senha = Column(String, nullable=False)

    ativo = Column(Boolean, default=True, nullable=False)
    admin = Column(Boolean, default=False, nullable=False)

    perfil = Column(Enum(PerfilEnum), default=PerfilEnum.INSTRUTOR)

    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    pedidos = relationship("Pedido", back_populates="usuario")


# ================= PEDIDO =================

class Pedido(BaseModel):
    __tablename__ = "pedidos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    status = Column(Enum(StatusPedido), default=StatusPedido.PENDENTE)
    preco = Column(Numeric(10, 2), default=0)

    usuario_id = Column(UUID(as_uuid=True), ForeignKey("usuarios.id"))
    usuario = relationship("Usuario", back_populates="pedidos")

    itens = relationship("ItemPedido", back_populates="pedido")

    def calcular_preco(self):
        self.preco = sum(
            item.preco_unitario * item.quantidade
            for item in self.itens
        )


# ================= ITEM =================

class ItemPedido(BaseModel):
    __tablename__ = "itens_pedido"

    id = Column(Integer, primary_key=True)

    nome = Column(String, nullable=False)
    quantidade = Column(Integer, nullable=False)
    preco_unitario = Column(Numeric(10, 2), nullable=False)

    pedido_id = Column(UUID(as_uuid=True), ForeignKey("pedidos.id"))
    pedido = relationship("Pedido", back_populates="itens")