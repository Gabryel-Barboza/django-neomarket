<p align="center">
  <img src="https://img.shields.io/badge/Django-6.0-092E20?style=for-the-badge&logo=django" alt="Django 6.0">
  <img src="https://img.shields.io/badge/DRF-3.17-A30000?style=for-the-badge&logo=django" alt="DRF 3.17">
  <img src="https://img.shields.io/badge/PostgreSQL-18-4169E1?style=for-the-badge&logo=postgresql" alt="PostgreSQL 18">
  <img src="https://img.shields.io/badge/JWT-Auth-000000?style=for-the-badge&logo=json-web-tokens" alt="JWT Auth">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker" alt="Docker Compose">
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python" alt="Python 3.13">
</p>

<h1 align="center">NeoMarket API</h1>

<p align="center">
  API RESTful de e-commerce construída com Django REST Framework.<br>
  Projeto de portfólio com foco em aprendizado progressivo: do <strong>Django puro</strong> ao <strong>DRF + JWT + Docker</strong>.
</p>

---

## Indice

- [Sobre](#sobre)
- [Stack](#stack)
- [Estrutura](#estrutura)
- [Funcionalidades](#funcionalidades)
- [Objetivos de Aprendizado](#objetivos-de-aprendizado)
- [Quick Start](#quick-start)
- [Endpoints](#endpoints)
- [Modelagem](#modelagem)
- [Variaveis de Ambiente](#variaveis-de-ambiente)

---

## Sobre

O **NeoMarket** comecou como um projeto Django monolítico para cadastro de produtos. Conforme avancou, migrou para uma **API RESTful** com Django REST Framework, autenticacao JWT, modelo de usuario customizado e containerizacao com Docker.

_Este repositorio documenta minha evolucao com o ecossistema Django._

---

## Stack

| Camada | Tecnologia |
|---|---|
| **Linguagem** | Python 3.13 |
| **Framework Web** | Django 6.0 |
| **API** | Django REST Framework 3.17 |
| **Autenticacao** | JWT (djangorestframework-simplejwt) |
| **Banco** | PostgreSQL 18 |
| **ORM** | Django ORM com select_related |
| **Container** | Docker + Docker Compose |
| **Config** | python-decouple (.env) |
| **Dev tools** | django-extensions, ipython, ruff |

---

## Estrutura

```
neomarket-api/
├── core/                      # Configuracoes do projeto Django
│   ├── settings.py            # Config central (DB, DRF, JWT, apps)
│   ├── urls.py                # Roteamento principal
│   ├── wsgi.py / asgi.py      # Entry points de deploy
│
├── users/                     # App de autenticacao e usuarios
│   ├── models.py              # User customizado (AbstractUser + UUID + email unico)
│   ├── admin.py               # Admin personalizado com forms customizados
│   ├── forms.py               # Forms de criacao/edicao de usuario
│   └── views.py               # (reservado para endpoins de usuario)
│
├── products/                  # App de produtos (core do negocio)
│   ├── models.py              # Product (UUID, owner, nome, preco, estoque)
│   ├── serializers.py         # ProductSerializer com validacoes e campo calculado
│   ├── views.py               # ProductViewSet (CRUD + soft-delete + desconto)
│   ├── urls.py                # Router do ViewSet
│   └── admin.py               # Admin com list/filter/search
│
├── compose.yml                # Orquestracao Django + PostgreSQL
├── Dockerfile                 # Imagem Python slim
├── start.sh                   # Entrypoint: migrate + runserver
├── pyproject.toml             # Dependencias e config do ruff
└── requirements.txt           # Lock de dependencias
```

---

## Funcionalidades

**Autenticacao**
- Login por **email** (USERNAME_FIELD = 'email')
- Tokens JWT (access + refresh)
- Modelo de usuario customizado com UUID publico

**Produtos**
- CRUD completo via `ModelViewSet`
- Busca por nome (`?search=teclado`)
- Filtro por preco minimo (`?min_price=50`)
- Paginacao (20 itens/pagina)
- Soft-delete: `perform_destroy` marca `is_active=False`

**Validacoes**
- Preco minimo de R$ 1,00
- Nomes genericos bloqueados (teste, product, etc.)
- Dono do produto atribuido automaticamente (`perform_create`)

**Extras**
- Campo calculado `is_premium` (preco > R$ 500)
- Action customizada `apply_discount` (desconto percentual 1%-99%)
- Owner serializado como objeto {id, username, email}

---

## Objetivos de Aprendizado

### Fase 1 — Django Core
- [x] Modelo de usuario customizado herdando `AbstractUser`
- [x] Admin personalizado com `UserAdmin` + forms customizados
- [x] Relacionamento ForeignKey entre modelos
- [x] Soft-delete (is_active) em operacoes de destruicao
- [x] string representation nos models (`__str__`)

### Fase 2 — Django REST Framework
- [x] ViewSets vs View + Serializer (abstracao do DRF)
- [x] `ModelViewSet` para CRUD automatizado
- [x] `DefaultRouter` para geracao automatica de URLs
- [x] `SerializerMethodField` para campos calculados
- [x] Validacao customizada em serializers (`validate_<field>`)
- [x] `to_representation` para serializacao aninhada
- [x] `perform_create` para injecao automatica do owner
- [x] Sobrescrita de `get_queryset` com filtros por query params

### Fase 3 — Autenticacao e Seguranca
- [x] JWT com `djangorestframework-simplejwt`
- [x] `IsAuthenticatedOrReadOnly` — leitura publica, escrita autenticada
- [x] UUID como identificador publico vs ID sequencial interno
- [x] Permissoes por action no ViewSet

### Fase 4 — Infraestrutura
- [x] Docker Compose: servico web + banco
- [x] Dockerfile multi-stage com Python slim
- [x] Healthcheck do PostgreSQL no Compose
- [x] Variaveis de ambiente com python-decouple
- [x] Configuracao regional pt-br / America/Sao_Paulo

---

## Quick Start

```bash
# 1. Clone o repositorio
git clone https://github.com/seu-usuario/neomarket-api.git
cd neomarket-api

# 2. Configure as variaveis de ambiente
cp .env.example .env
# Edite o .env com suas credenciais

# 3. Suba com Docker
docker compose up -d

# 4. Acesse
#    API:    http://localhost:8080/products/
#    Admin:  http://localhost:8080/admin/
#    Token:  POST http://localhost:8080/api/token/
```

> Para rodar sem Docker: `pip install -r requirements.txt && python manage.py migrate && python manage.py runserver`

---

## Endpoints

| Metodo | Rota | Autenticacao | Descricao |
|---|---|---|---|
| POST | `/api/token/` | — | Obter token JWT |
| POST | `/api/refreshtoken/` | — | Refresh token |
| GET | `/products/` | — | Listar produtos (paginado) |
| POST | `/products/` | JWT | Criar produto |
| GET | `/products/{uuid}/` | — | Detalhe do produto |
| PUT | `/products/{uuid}/` | JWT | Atualizar produto |
| PATCH | `/products/{uuid}/` | JWT | Atualizar parcial |
| DELETE | `/products/{uuid}/` | JWT | "Deletar" (soft-delete) |
| POST | `/products/{uuid}/apply_discount/` | JWT | Aplicar desconto |

**Query params:** `?search=nome&min_price=100`

---

## Modelagem

```
┌──────────────────────────┐
│          User            │
├──────────────────────────┤
│ id (PK, interno)         │
│ uuid (UUID, publico)     │
│ email (unique, login)    │
│ username                 │
│ password                 │
│ is_active / is_staff     │
└────────────┬─────────────┘
             │ 1
             │
    FK: owner│
             │ N
┌────────────┴─────────────┐
│         Product           │
├──────────────────────────┤
│ id (PK, interno)          │
│ uuid (UUID, publico)      │
│ name (str, 100)           │
│ price (Decimal 12,2)      │
│ stock (Integer)           │
│ is_active (bool)          │
│ created_at (datetime)     │
│ owner → User              │
└───────────────────────────┘
```

---

## Variaveis de Ambiente

```env
# PostgreSQL
POSTGRES_USER=postgre
POSTGRES_PASSWORD=neomarket_secret
POSTGRES_DB=neomarket-main
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Django
DJANGO_SECRET_KEY=sua_chave_aqui
DJANGO_DEBUG=True
DJANGO_PORT=8080
```

---

<p align="center">
  Projeto de portfolio — Django • DRF • JWT • Docker
</p>
