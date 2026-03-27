from pydantic import BaseModel
from typing import List
from uuid import UUID


# =========================================================
# SCHEMA - CRIAR/ATUALIZAR ITEM DE PEDIDO
# =========================================================
class ItemPedidoSchema(BaseModel):
    """Schema para criar ou atualizar um item de pedido."""
    nome: str
    quantidade: int
    preco_unitario: float

    class Config:
        from_attributes = True


# =========================================================
# SCHEMA - RESPOSTA ITEM DE PEDIDO
# =========================================================
class ItemPedidoResponseSchema(BaseModel):
    """Schema para retornar dados de um item de pedido."""
    id: int
    nome: str
    quantidade: int
    preco_unitario: float
    pedido_id: UUID

    class Config:
        from_attributes = True