# Arquitetura do NeoMarket API

Guia de referencia rapida para lembrar como cada peca funciona e por que foi construida assim.

---

## core/ — Nucleo do Projeto

### settings.py — O Cérebro

| Variavel | Valor | Por que? |
|---|---|---|
| `AUTH_USER_MODEL` | `users.User` | Substitui o User padrao do Django pelo customizado |
| `REST_FRAMEWORK` | JWT + paginacao 20pp | Protege a API e evita payloads gigantes |
| `DATABASES` | PostgreSQL via `python-decouple` | Separa config do codigo (.env) |
| `LANGUAGE_CODE` | `pt-br` | Localizacao brasileira |
| `TIME_ZONE` | `America/Sao_Paulo` | Horario BR |
| `STATICFILES_DIR` | `BASE_DIR / 'static'` | Para servir arquivos estaticos em dev |

**Macete:** Toda config sai do `.env` com `config('NOME')` do `decouple`. Nada de `os.environ` na mao.

### urls.py — O Guarda de Transito

```
/admin/           → Django Admin
/api/token/       → POST (email + senha → JWT)
/api/refreshtoken/ → POST (refresh → novo access)
/products/        → Router do ProductViewSet
```

**Macete:** O router do DRF substitui a necessidade de declarar cada CRUD manualmente. O `DefaultRouter` gera:
- GET/POST `/products/`
- GET/PUT/PATCH/DELETE `/products/{uuid}/`

---

## users/ — Autenticacao e Usuarios

### models.py

```python
class User(AbstractUser):
    uuid = UUIDField(unique=True, default=uuid4)  # ID publico
    email = EmailField(unique=True)                # Login
    USERNAME_FIELD = 'email'                       # Login por email
    REQUIRED_FIELDS = ('username',)                # username ainda obrigatorio
```

**O que aprendi aqui:**
- `AbstractUser` ja vem com username, password, is_active, is_staff, date_joined
- Basta adicionar campos extras e apontar o `USERNAME_FIELD`
- UUID serve como identificador publico (nao exponho o ID sequencial)
- O email precisa ser `unique=True` para funcionar como login

**Macete:** `USERNAME_FIELD` define qual campo e usado no login. O campo apontado precisa ser `unique=True`. `REQUIRED_FIELDS` sao os campos extras pedidos no `createsuperuser`.

### admin.py

```python
class UserAdmin(BaseUserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    list_display = ('id', 'username', 'email', 'is_staff', 'is_active')
    search_fields = ('username', 'email')
```

**O que aprendi aqui:**
- `UserAdmin` do Django permite personalizar a interface admin
- `add_form` vs `form`: um para criacao, outro para edicao
- `add_fieldsets` controla quais campos aparecem ao criar usuario

### forms.py

```python
class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')
```

**O que aprendi aqui:**
- `UserCreationForm` e `UserChangeForm` sao as classes base
- Herdando delas e apontando o `model` para o User customizado, o admin funciona direitinho
- Nao precisa redefinir password — os forms base ja cuidam disso

---

## products/ — Core do Negocio

### models.py

```python
class Product(models.Model):
    uuid = UUIDField(unique=True, default=uuid4)
    owner = ForeignKey(User, on_delete=CASCADE, related_name='products')
    name = CharField(max_length=100)
    price = DecimalField(max_digits=12, decimal_places=2)
    stock = IntegerField()
    is_active = BooleanField(default=True)  # Soft-delete
    created_at = DateTimeField(auto_now_add=True)
```

**O que aprendi aqui:**
- `ForeignKey(related_name='products')` permite `user.products.all()` — o "lado inverso" do relacionamento
- `DecimalField(max_digits=12, decimal_places=2)` para precos sem erro de ponto flutuante
- `auto_now_add=True` seta a data apenas na criacao
- `is_active` e a flag de soft-delete (nunca deletamos de verdade)

**Macete:** `on_delete=CASCADE` significa: se o usuario for deletado, todos os produtos dele vao junto. Para e-commerce real, usar `PROTECT` ou `SET_NULL`.

### serializers.py

```python
class ProductSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source='uuid', read_only=True)
    is_premium = serializers.SerializerMethodField()
```

| Metodo | Funcao |
|---|---|
| `validate_price(value)` | Garante preco >= 1 |
| `validate_name(value)` | Bloqueia nomes genericos |
| `get_is_premium(obj)` | Calcula se e premium (price > 500) |
| `to_representation(instance)` | Serializa owner como objeto aninhado |

**O que aprendi aqui:**
- `source='uuid'` mapeia o campo `id` do JSON para `uuid` do model — o cliente ve UUID mas o banco usa ID sequencial
- `SerializerMethodField` cria campos que nao existem no banco (calculados em tempo real)
- `validate_<campo>` sao hooks de validacao chamados automaticamente pelo DRF
- `to_representation` e o ponto de extensao para modificar o JSON de saida

**Macete:** O `read_only=True` no campo `id` impede que o cliente tente enviar um UUID na criacao.

### views.py

```python
class ProductViewset(ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]
```

| Metodo | Comportamento |
|---|---|
| `get_queryset()` | Filtra `is_active=True`, aceita `?search=` e `?min_price=` |
| `perform_create()` | Injeta `owner=self.request.user` automaticamente |
| `perform_destroy()` | Nao deleta — seta `is_active=False` (soft-delete) |
| `apply_discount()` | Action customizada: calcula desconto percentual e salva |

**O que aprendi aqui:**
- `ModelViewSet` fornece automaticamente: list, create, retrieve, update, partial_update, destroy
- `perform_create` / `perform_update` / `perform_destroy` sao hooks antes da persistencia
- `@action(detail=True, methods=['post'])` cria rotas extras alem do CRUD padrao
- `IsAuthenticatedOrReadOnly` libera GET para qualquer um, mas exige token para POST/PUT/DELETE
- `select_related('owner')` resolve o N+1 query problem — em vez de N queries para o owner, faz 1 JOIN so

**Macete:** `get_queryset()` e sobrescrito em vez de `queryset = ...` quando precisamos de filtros dinamicos. Se fosse fixo, usar o atributo direto e mais simples.

### urls.py

```python
router = DefaultRouter()
router.register(r'products', ProductViewset, basename='products')
urlpatterns = [path('', include(router.urls))]
```

**O que aprendi aqui:**
- `DefaultRouter` gera automaticamente:
  - `products/` → GET (list), POST (create)
  - `products/{uuid}/` → GET (retrieve), PUT (update), PATCH (partial_update), DELETE (destroy)
  - `products/{uuid}/apply_discount/` → POST (action)
- `basename` e necessario quando o ViewSet nao tem `queryset` definido como atributo

---

## Docker — Containerizacao

### compose.yml

```yaml
services:
  server:   # Django em 0.0.0.0:8080
  db:       # PostgreSQL 18 com healthcheck
```

**O que aprendi aqui:**
- `depends_on` com `condition: service_healthy` garante que o Django so sobe depois do banco estar pronto
- Volumes nomeados (`django-uploads`, `postgres-data`) persistem dados mesmo com `docker compose down`
- `env_file: .env` injeta as variaveis automaticamente — o `python-decouple` le direto de la

### Dockerfile

```dockerfile
FROM python:3.13.12-slim-bookworm
RUN apt-get install -y libpq-dev gcc  # psycopg precisa compilar
```

### start.sh

```bash
python manage.py migrate      # Sempre roda migrations na inicializacao
python manage.py runserver 0.0.0.0:8080
```

**O que aprendi aqui:**
- `libpq-dev` e necessario para compilar o `psycopg` (driver PostgreSQL do Python)
- O slim-bookworm mantem a imagem leve (~120MB base)
- O `start.sh` garante que migrations sempre rodem — util em dev

---

## JWT — Autenticacao

### Fluxo

```
Cliente                    Servidor
  │                          │
  │ POST /api/token/         │
  │ { email, password }      │
  │─────────────────────────>│
  │                          │ Gera access + refresh
  │ { access, refresh }      │
  │<─────────────────────────│
  │                          │
  │ GET /products/ (publico) │
  │─────────────────────────>│
  │                          │ (sem token → ok, leitura)
  │                          │
  │ POST /products/          │
  │ Authorization: Bearer    │
  │ <access_token>           │
  │ { nome, preco, stock }   │
  │─────────────────────────>│
  │                          │ Valida JWT, extrai user
  │ 201 Created              │
  │<─────────────────────────│
```

**O que aprendi aqui:**
- `simplejwt` ja fornece `TokenObtainPairView` e `TokenRefreshView` prontos
- Basta configurar `DEFAULT_AUTHENTICATION_CLASSES` no settings.py
- O token JWT contem o user_id — o DRF extrai o usuario automaticamente
- `IsAuthenticatedOrReadOnly` e uma permission class que faz a ponte: GET liberado, resto precisa de token

---

## Boas Praticas Aplicadas

| Pratica | Onde | Por que |
|---|---|---|
| `select_related` | `views.py:get_queryset()` | Evita N+1 queries em relacoes FK |
| UUID publico vs ID interno | Ambos os models | Seguranca: nao expor sequencial |
| Soft-delete | `views.py:perform_destroy()` | Preservar integridade de dados |
| Validacao no serializer | `serializers.py:validate_*()` | Separar regras de negocio da view |
| ViewSet + Router | `products/urls.py` | Menos codigo, menos bugs |
| python-decouple | `settings.py` | 12-factor app: config no ambiente |
| Docker Compose | `compose.yml` | Ambiente replicavel |
| `related_name` | `products/models.py` | Navegacao semantica no ORM |

---

## Roadmap / Proximos Passos

- [ ] Endpoints de usuario (`/users/me`, `/users/register/`)
- [ ] Upload de imagens com `ImageField`
- [ ] Categorias / tags (ManyToMany)
- [ ] Carrinho de compras
- [ ] Testes com pytest + factory_boy
- [ ] CI/CD com GitHub Actions
- [ ] Deploy (Render / Railway / Fly.io)
