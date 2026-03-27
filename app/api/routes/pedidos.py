from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.dependencies import pegar_sessao, verificar_token
from app.models.models import ItemPedido, Pedido, Usuario, StatusPedido
from app.schemas.item_pedido_schema import ItemPedidoSchema, ItemPedidoResponseSchema
from app.schemas.pedido_schema import (
    PedidoSchema,
    PedidoResponseSchema,
    ListarPedidosResponseSchema
)


# =========================================================
# CONFIGURAÇÃO DO ROUTER
# =========================================================
pedidos_router = APIRouter(
    prefix="/pedidos",
    tags=["Pedidos"],
    dependencies=[Depends(verificar_token)]
)


# =========================================================
# ENDPOINT - HOME DOS PEDIDOS
# =========================================================
@pedidos_router.get("/", response_model=dict)
async def home_pedidos(usuario: Usuario = Depends(verificar_token)):
    """
    Rota padrão de pedidos.
    Retorna uma mensagem de boas-vindas ao usuário autenticado.
    """
    return {
        "mensagem": "Bem-vindo ao sistema de pedidos",
        "usuario_id": str(usuario.id),
        "usuario_nome": usuario.nome
    }


# =========================================================
# ENDPOINT - CRIAR NOVO PEDIDO
# =========================================================
@pedidos_router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def criar_pedido(
    session: Session = Depends(pegar_sessao),
    usuario: Usuario = Depends(verificar_token)
):
    """
    Cria um novo pedido para o usuário autenticado.
    
    - O pedido é criado com status 'PENDENTE'
    - O usuario_id é obtido automaticamente do token JWT
    - Retorna o ID do novo pedido criado
    """
    try:
        novo_pedido = Pedido(usuario_id=usuario.id, status=StatusPedido.PENDENTE)
        session.add(novo_pedido)
        session.commit()
        session.refresh(novo_pedido)
        
        return {
            "mensagem": "Pedido criado com sucesso",
            "pedido_id": str(novo_pedido.id),
            "status": novo_pedido.status.value,
            "preco": float(novo_pedido.preco)
        }
    except Exception as e:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao criar pedido: {str(e)}"
        )


# =========================================================
# ENDPOINT - LISTAR PEDIDOS DO USUÁRIO
# =========================================================
@pedidos_router.get("/meus-pedidos", response_model=ListarPedidosResponseSchema)
async def listar_meus_pedidos(
    session: Session = Depends(pegar_sessao),
    usuario: Usuario = Depends(verificar_token)
):
    """
    Lista todos os pedidos do usuário autenticado.
    
    - Retorna apenas os pedidos do usuário logado
    - Inclui itens de cada pedido
    """
    pedidos = session.query(Pedido).filter(Pedido.usuario_id == usuario.id).all()
    
    return {
        "total": len(pedidos),
        "pedidos": pedidos
    }


# =========================================================
# ENDPOINT - LISTAR TODOS OS PEDIDOS (ADMIN ONLY)
# =========================================================
@pedidos_router.get("/admin/listar-todos", response_model=ListarPedidosResponseSchema)
async def listar_todos_pedidos(
    session: Session = Depends(pegar_sessao),
    usuario: Usuario = Depends(verificar_token)
):
    """
    Lista TODOS os pedidos do sistema.
    
    - Apenas usuários ADMIN podem acessar
    - Retorna pedidos de todos os usuários
    """
    if not usuario.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas administradores podem listar todos os pedidos"
        )
    
    pedidos = session.query(Pedido).all()
    
    return {
        "total": len(pedidos),
        "pedidos": pedidos
    }


# =========================================================
# ENDPOINT - OBTER DETALHES DE UM PEDIDO
# =========================================================
@pedidos_router.get("/{pedido_id}", response_model=PedidoResponseSchema)
async def obter_pedido(
    pedido_id: UUID,
    session: Session = Depends(pegar_sessao),
    usuario: Usuario = Depends(verificar_token)
):
    """
    Obtém os detalhes de um pedido específico.
    
    - Usuários comuns podem ver apenas seus próprios pedidos
    - Administradores podem ver qualquer pedido
    """
    pedido = session.query(Pedido).filter(Pedido.id == pedido_id).first()
    
    if not pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido não encontrado"
        )
    
    # Validar autorização
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para visualizar este pedido"
        )
    
    return pedido


# =========================================================
# ENDPOINT - ADICIONAR ITEM AO PEDIDO
# =========================================================
@pedidos_router.post("/{pedido_id}/itens", response_model=dict, status_code=status.HTTP_201_CREATED)
async def adicionar_item_pedido(
    pedido_id: UUID,
    item_schema: ItemPedidoSchema,
    session: Session = Depends(pegar_sessao),
    usuario: Usuario = Depends(verificar_token)
):
    """
    Adiciona um novo item a um pedido existente.
    
    - O pedido deve ser do usuário ou o usuário deve ser admin
    - Após adicionar o item, o preço total do pedido é recalculado
    """
    # Verificar se o pedido existe
    pedido = session.query(Pedido).filter(Pedido.id == pedido_id).first()
    if not pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido não encontrado"
        )
    
    # Validar autorização
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para modificar este pedido"
        )
    
    # Validar status do pedido
    if pedido.status != StatusPedido.PENDENTE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Não é possível adicionar itens a um pedido {pedido.status.value}"
        )
    
    try:
        # Criar novo item
        novo_item = ItemPedido(
            nome=item_schema.nome,
            quantidade=item_schema.quantidade,
            preco_unitario=item_schema.preco_unitario,
            pedido_id=pedido_id
        )
        
        session.add(novo_item)
        session.flush()
        
        # Recalcular preço do pedido
        pedido.calcular_preco()
        session.commit()
        session.refresh(novo_item)
        
        return {
            "mensagem": "Item adicionado com sucesso",
            "item_id": novo_item.id,
            "nome": novo_item.nome,
            "quantidade": novo_item.quantidade,
            "preco_unitario": float(novo_item.preco_unitario),
            "preco_total_pedido": float(pedido.preco)
        }
    except Exception as e:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao adicionar item: {str(e)}"
        )


# =========================================================
# ENDPOINT - REMOVER ITEM DO PEDIDO
# =========================================================
@pedidos_router.delete("/{pedido_id}/itens/{item_id}", response_model=dict)
async def remover_item_pedido(
    pedido_id: UUID,
    item_id: int,
    session: Session = Depends(pegar_sessao),
    usuario: Usuario = Depends(verificar_token)
):
    """
    Remove um item de um pedido.
    
    - O pedido deve ser do usuário ou o usuário deve ser admin
    - Após remover o item, o preço total do pedido é recalculado
    """
    # Verificar se o pedido existe
    pedido = session.query(Pedido).filter(Pedido.id == pedido_id).first()
    if not pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido não encontrado"
        )
    
    # Validar autorização
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para modificar este pedido"
        )
    
    # Verificar status do pedido
    if pedido.status != StatusPedido.PENDENTE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Não é possível remover itens de um pedido {pedido.status.value}"
        )
    
    # Verificar se o item existe e pertence ao pedido
    item = session.query(ItemPedido).filter(
        ItemPedido.id == item_id,
        ItemPedido.pedido_id == pedido_id
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item não encontrado no pedido"
        )
    
    try:
        session.delete(item)
        session.flush()
        
        # Recalcular preço do pedido
        pedido.calcular_preco()
        session.commit()
        
        return {
            "mensagem": "Item removido com sucesso",
            "quantidade_itens_restantes": len(pedido.itens),
            "preco_total_pedido": float(pedido.preco)
        }
    except Exception as e:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao remover item: {str(e)}"
        )


# =========================================================
# ENDPOINT - FINALIZAR PEDIDO
# =========================================================
@pedidos_router.post("/{pedido_id}/finalizar", response_model=dict)
async def finalizar_pedido(
    pedido_id: UUID,
    session: Session = Depends(pegar_sessao),
    usuario: Usuario = Depends(verificar_token)
):
    """
    Finaliza um pedido (muda o status para FINALIZADO).
    
    - Apenas o proprietário do pedido ou admin pode finalizar
    - O pedido deve estar em status PENDENTE
    - Após finalizar, não é possível adicionar/remover itens
    """
    pedido = session.query(Pedido).filter(Pedido.id == pedido_id).first()
    
    if not pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido não encontrado"
        )
    
    # Validar autorização
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para finalizar este pedido"
        )
    
    # Validar status
    if pedido.status != StatusPedido.PENDENTE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Pedido não pode ser finalizado. Status atual: {pedido.status.value}"
        )
    
    # Validar se tem itens
    if not pedido.itens:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é possível finalizar um pedido sem itens"
        )
    
    try:
        pedido.status = StatusPedido.FINALIZADO
        session.commit()
        session.refresh(pedido)
        
        return {
            "mensagem": "Pedido finalizado com sucesso",
            "pedido_id": str(pedido.id),
            "status": pedido.status.value,
            "preco_final": float(pedido.preco),
            "quantidade_itens": len(pedido.itens)
        }
    except Exception as e:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao finalizar pedido: {str(e)}"
        )


# =========================================================
# ENDPOINT - CANCELAR PEDIDO
# =========================================================
@pedidos_router.post("/{pedido_id}/cancelar", response_model=dict)
async def cancelar_pedido(
    pedido_id: UUID,
    session: Session = Depends(pegar_sessao),
    usuario: Usuario = Depends(verificar_token)
):
    """
    Cancela um pedido (muda o status para CANCELADO).
    
    - Apenas o proprietário do pedido ou admin pode cancelar
    - Pedidos finalizados não podem ser cancelados
    """
    pedido = session.query(Pedido).filter(Pedido.id == pedido_id).first()
    
    if not pedido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido não encontrado"
        )
    
    # Validar autorização
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para cancelar este pedido"
        )
    
    # Validar status
    if pedido.status == StatusPedido.CANCELADO:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este pedido já foi cancelado"
        )
    
    if pedido.status == StatusPedido.FINALIZADO:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pedidos finalizados não podem ser cancelados"
        )
    
    try:
        pedido.status = StatusPedido.CANCELADO
        session.commit()
        session.refresh(pedido)
        
        return {
            "mensagem": "Pedido cancelado com sucesso",
            "pedido_id": str(pedido.id),
            "status": pedido.status.value
        }
    except Exception as e:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao cancelar pedido: {str(e)}"
        )