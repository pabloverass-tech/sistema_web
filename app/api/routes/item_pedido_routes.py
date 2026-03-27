"""
ARQUIVO DEPRECADO

Este arquivo foi descontinuado.
Todos os endpoints de itens de pedido foram integrados no arquivo:
app/api/routes/pedidos.py

Endpoints disponíveis:
- POST   /pedidos/{pedido_id}/itens           - Adicionar item ao pedido
- DELETE /pedidos/{pedido_id}/itens/{item_id} - Remover item do pedido
- GET    /pedidos/{pedido_id}                 - Obter detalhes do pedido (com itens)

Para manutenção futura, consulte o arquivo pedidos.py
"""
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=400, detail="você não tem autorização para fazer essa modificação")
    pedido.status = "FINALIZADO"
    session.commit()
    return {
        "mensagem": f"Pedido número: {pedido.id} finalizado com sucesso",
        "pedido": pedido
    }
    

# vizualizar 1 pedido
@order_router.get("/pedido/{id_pedido}")
async def finalizar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    pedido = session.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=400, detail="você não tem autorização para fazer essa modificação")
    return {
        "quantidade_itens_pedido": len(pedido.itens),
        "pedido": pedido
    }

# Vizualizar todos os pedidos de 1 usuário
@order_router.get("/listar/pedidos-usuario", response_model=List[RespondePedidosSchema])
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    pedidos = session.query(Pedido).filter(Pedido.usuario==usuario.id).all()
    return pedidos

# Vizualizar todos os pedidos de 1 usuário
@order_router.get("/listar/pedidos-usuario")
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    pedidos = session.query(Pedido).filter(Pedido.usuario==usuario.id)
    return {
        "pedidos": pedidos
    }