from pydantic import BaseModel
from typing import List
from uuid import UUID

from app.schemas.item_pedido_schema import ItemPedidoResponseSchema


# =========================================================
# SCHEMA - CRIAR PEDIDO
# =========================================================
class PedidoSchema(BaseModel):
    """Schema para criar um novo pedido. O usuario_id é obtido do token JWT."""
    pass

    class Config:
        from_attributes = True


# =========================================================
# SCHEMA - RESPOSTA PEDIDO
# =========================================================
class PedidoResponseSchema(BaseModel):
    """Schema para retornar dados de um pedido com seus itens."""
    id: UUID
    status: str
    preco: float
    usuario_id: UUID
    itens: List[ItemPedidoResponseSchema] = []

    class Config:
        from_attributes = True


# =========================================================
# SCHEMA - LISTAR PEDIDOS
# =========================================================
class ListarPedidosResponseSchema(BaseModel):
    """Schema para retornar lista de pedidos."""
    total: int
    pedidos: List[PedidoResponseSchema]

    class Config:
        from_attributes = True