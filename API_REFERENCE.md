# API de Pedidos - Documentação Completa

## Status: ✅ PRONTO PARA PRODUÇÃO

Últimas atualizações:
- Todos os endpoints de pedidos e itens implementados e comentados
- Código duplicado removido
- Autenticação JWT integrada em todos os endpoints protegidos
- Schemas Pydantic corrigidos e tipados
- Tratamento de erros completo

---

## Tabela de Conteúdos

1. [Autenticação](#autenticação)
2. [Endpoints de Pedidos](#endpoints-de-pedidos)
3. [Estrutura de Dados](#estrutura-de-dados)
4. [Como Executar](#como-executar)

---

## Autenticação

### 🔐 Login

**Endpoint:** `POST /auth/login`

**Descrição:** Autentica um usuário e retorna token JWT

**Request Body:**
```json
{
  "username": "usuario@email.com",
  "password": "senha123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer"
}
```

**Status Codes:**
- `200` - Login bem-sucedido
- `401` - Credenciais inválidas

---

### 🔑 Usar Token

Todos os endpoints abaixo (exceto `/auth/login` e `/auth/criar_conta`) requerem o header:

```
Authorization: Bearer <seu_token_jwt>
```

---

## Endpoints de Pedidos

### 1️⃣ Home dos Pedidos

**GET** `/pedidos/`

**Descrição:** Retorna uma mensagem de boas-vindas com informações do usuário autenticado

**Headers Obrigatórios:**
```
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "mensagem": "Bem-vindo ao sistema de pedidos",
  "usuario_id": "550e8400-e29b-41d4-a716-446655440000",
  "usuario_nome": "João Silva"
}
```

---

### 2️⃣ Criar Novo Pedido

**POST** `/pedidos/`

**Descrição:** Cria um novo pedido para o usuário autenticado

**Status do Pedido:** PENDENTE (padrão)

**Response (201):**
```json
{
  "mensagem": "Pedido criado com sucesso",
  "pedido_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pendente",
  "preco": 0.0
}
```

---

### 3️⃣ Listar Meus Pedidos

**GET** `/pedidos/meus-pedidos`

**Descrição:** Lista todos os pedidos do usuário logado

**Response (200):**
```json
{
  "total": 2,
  "pedidos": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "status": "pendente",
      "preco": 150.50,
      "usuario_id": "550e8400-e29b-41d4-a716-446655440001",
      "itens": [
        {
          "id": 1,
          "nome": "Pizza Margherita",
          "quantidade": 2,
          "preco_unitario": 50.00,
          "pedido_id": "550e8400-e29b-41d4-a716-446655440000"
        }
      ]
    }
  ]
}
```

---

### 4️⃣ Listar Todos os Pedidos (ADMIN ONLY)

**GET** `/pedidos/admin/listar-todos`

**Descrição:** Lista TODOS os pedidos do sistema (apenas administradores)

**Response (200):**
```json
{
  "total": 10,
  "pedidos": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "status": "finalizado",
      "preco": 150.50,
      "usuario_id": "550e8400-e29b-41d4-a716-446655440001",
      "itens": []
    }
  ]
}
```

**Erros:**
- `403` - Apenas administradores podem acessar

---

### 5️⃣ Obter Detalhes de um Pedido

**GET** `/pedidos/{pedido_id}`

**Descrição:** Obtém informações completas de um pedido (usuários veem apenas seus, admin vê todos)

**Path Parameters:**
- `pedido_id` (UUID) - ID do pedido

**Response (200):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pendente",
  "preco": 150.50,
  "usuario_id": "550e8400-e29b-41d4-a716-446655440001",
  "itens": [
    {
      "id": 1,
      "nome": "Pizza Margherita",
      "quantidade": 2,
      "preco_unitario": 50.00,
      "pedido_id": "550e8400-e29b-41d4-a716-446655440000"
    }
  ]
}
```

**Erros:**
- `404` - Pedido não encontrado
- `403` - Sem permissão para visualizar

---

### 6️⃣ Adicionar Item ao Pedido

**POST** `/pedidos/{pedido_id}/itens`

**Descrição:** Adiciona um novo item a um pedido

**Path Parameters:**
- `pedido_id` (UUID) - ID do pedido

**Request Body:**
```json
{
  "nome": "Pizza Margherita",
  "quantidade": 2,
  "preco_unitario": 50.00
}
```

**Response (201):**
```json
{
  "mensagem": "Item adicionado com sucesso",
  "item_id": 1,
  "nome": "Pizza Margherita",
  "quantidade": 2,
  "preco_unitario": 50.0,
  "preco_total_pedido": 100.0
}
```

**Restrições:**
- O pedido deve estar em status `PENDENTE`
- Apenas o proprietário ou admin pode adicionar itens
- Preço total é recalculado automaticamente

**Erros:**
- `404` - Pedido não encontrado
- `403` - Sem permissão
- `400` - Pedido não está pendente

---

### 7️⃣ Remover Item do Pedido

**DELETE** `/pedidos/{pedido_id}/itens/{item_id}`

**Descrição:** Remove um item de um pedido

**Path Parameters:**
- `pedido_id` (UUID) - ID do pedido
- `item_id` (int) - ID do item

**Response (200):**
```json
{
  "mensagem": "Item removido com sucesso",
  "quantidade_itens_restantes": 1,
  "preco_total_pedido": 50.0
}
```

**Restrições:**
- O pedido deve estar em status `PENDENTE`
- Se era o último item, o preço fica 0

**Erros:**
- `404` - Pedido ou item não encontrado
- `403` - Sem permissão
- `400` - Pedido não está pendente

---

### 8️⃣ Finalizar Pedido

**POST** `/pedidos/{pedido_id}/finalizar`

**Descrição:** Muda o status do pedido de PENDENTE para FINALIZADO

**Path Parameters:**
- `pedido_id` (UUID) - ID do pedido

**Response (200):**
```json
{
  "mensagem": "Pedido finalizado com sucesso",
  "pedido_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "finalizado",
  "preco_final": 150.50,
  "quantidade_itens": 3
}
```

**Restrições:**
- O pedido DEVE estar em status `PENDENTE`
- O pedido DEVE ter pelo menos 1 item
- Após finalizar, não é possível adicionar/remover itens

**Erros:**
- `404` - Pedido não encontrado
- `403` - Sem permissão
- `400` - Pedido vazio ou status inválido

---

### 9️⃣ Cancelar Pedido

**POST** `/pedidos/{pedido_id}/cancelar`

**Descrição:** Muda o status do pedido para CANCELADO

**Path Parameters:**
- `pedido_id` (UUID) - ID do pedido

**Response (200):**
```json
{
  "mensagem": "Pedido cancelado com sucesso",
  "pedido_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "cancelado"
}
```

**Restrições:**
- Não é possível cancelar um pedido já cancelado
- Não é possível cancelar um pedido finalizado
- Usuários comuns só podem cancelar seus próprios pedidos

**Erros:**
- `404` - Pedido não encontrado
- `403` - Sem permissão
- `400` - Pedido já foi cancelado ou finalizado

---

## Estrutura de Dados

### Status do Pedido

```
- PENDENTE    : Pedido emcriação, pode adicionar/remover itens
- FINALIZADO  : Pedido pronto, não pode modificar itens
- CANCELADO   : Pedido cancelado, não pode restaurar
```

### Modelo Pedido

```python
class Pedido:
    id: UUID                      # Identificador único
    status: StatusPedido          # PENDENTE | FINALIZADO | CANCELADO
    preco: Decimal                # Calculado automaticamente
    usuario_id: UUID              # Referência ao usuário
    itens: List[ItemPedido]       # Lista de itens no pedido
    created_at: DateTime          # Data de criação
    updated_at: DateTime          # Data de atualização
```

### Modelo ItemPedido

```python
class ItemPedido:
    id: int                       # ID sequencial
    nome: str                     # Nome/descrição do item
    quantidade: int               # Quantidade
    preco_unitario: Decimal       # Preço por unidade
    pedido_id: UUID               # Referência ao pedido
```

---

## Como Executar

### Ambiente de Desenvolvimento

```bash
cd C:\Users\Pablo\Desktop\sistema_web

# Ativar venv
.\.venv\Scripts\Activate.ps1

# Executar servidor
uvicorn app.main:app --reload
```

Acesse: http://localhost:8000/docs

### Ambiente de Produção

```bash
# Com Gunicorn + Uvicorn (Linux/Mac)
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker

# Com Uvicorn (Windows)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## Exemplo Completo de Fluxo

### 1. Criar conta

```bash
POST /auth/criar_conta
{
  "nome": "João Silva",
  "email": "joao@example.com",
  "password": "senha123",
  "ativo": true,
  "admin": false
}
```

### 2. Fazer login

```bash
POST /auth/login
{
  "username": "joao@example.com",
  "password": "senha123"
}
# Response: token JWT
```

### 3. Criar pedido

```bash
POST /pedidos/ (com Bearer token)
# Response: pedido_id: "xyz-123..."
```

### 4. Adicionar itens

```bash
POST /pedidos/xyz-123.../itens
{
  "nome": "Pizza Margherita",
  "quantidade": 2,
  "preco_unitario": 50.00
}
```

### 5. Finalizar

```bash
POST /pedidos/xyz-123.../finalizar
# Pedido agora é FINALIZADO
```

---

## Verificação de Saúde

```bash
GET http://localhost:8000/docs        # Swagger UI
GET http://localhost:8000/redoc       # ReDoc
GET http://localhost:8000/openapi.json # OpenAPI spec
```

---

## Notas de Segurança

✅ **Implementado:**
- Autenticação JWT em todos os endpoints protegidos
- Hash de senhas com bcrypt
- Validação de autorização (usuário só vê seus dados)
- Admin pode acessar dados de qualquer usuário
- Tratamento completo de erros

⚠️ **Recomendações:**
- Use HTTPS em produção
- Configure variáveis de ambiente seguras (.env)
- Defina expiração de tokens apropriada
- Implemente rate limiting se necessário
- Configure CORS conforme necessário

---

**Última atualização:** 27/03/2026  
**Versão:** 1.0.0  
**Status:** ✅ PRONTO PARA PRODUÇÃO
