#  Seller Intelligence AI

> Copilot de Inteligência Artificial para vendedores de e-commerce que transforma cadastros simples em anúncios altamente persuasivos e prontos para conversão.

O **Seller Intelligence AI** é uma API desenvolvida em Python com **FastAPI** que automatiza a criação de títulos e descrições otimizadas para produtos de e-commerce. A aplicação conta com autenticação segura JWT, persistência em banco de dados SQLite assíncrono e integração com serviço de IA para aplicação automática das *copies* geradas no banco de dados.

---

##  Tecnologias Utilizadas

- **Linguagem:** Python 3.12+
- **Framework Web:** [FastAPI](https://fastapi.tiangolo.com/)
- **Servidor ASGI:** Uvicorn
- **ORM & Banco de Dados:** SQLAlchemy (Async) + SQLite
- **Validação de Dados:** Pydantic v2
- **Segurança & Autenticação:** OAuth2 com Password Hashing (Passlib/Bcrypt) e Tokens JWT (PyJWT)
- **Integração de IA:** OpenAI / Mock AI Service

---

## ✨ Funcionalidades Principais

-  **Autenticação & Usuários:** Cadastro de usuários e login com geração de tokens JWT.
-  **Gestão de Produtos (CRUD):** Criação, listagem, atualização e remoção de produtos vinculados aos seus donos.
-  **Geração de Copies por IA:** Endpoint `/api/v1/ai/generate/{product_id}` que gera títulos e descrições persuasivas com emojis e atualiza automaticamente o produto no banco de dados.
-  **Documentação Interativa:** Documentação automática gerada via Swagger UI e ReDoc.

---

