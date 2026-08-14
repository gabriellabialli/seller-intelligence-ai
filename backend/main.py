import os
import hashlib
import secrets
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship

# Configuração Flexível do Banco de Dados (SQLite em dev local, PostgreSQL em produção)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./sql_app.db")

# Ajuste automático caso o servidor retorne a URL antiga com "postgres://"
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# SQLite precisa do argumento check_same_thread, já PostgreSQL/MySQL não
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Modelos do Banco de Dados
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    products = relationship("Product", back_populates="owner")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    price = Column(Float)
    sku = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    owner_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="products")


Base.metadata.create_all(bind=engine)


# Schemas Pydantic
class UserCreate(BaseModel):
    name: Optional[str] = None
    email: str
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class ProductCreate(BaseModel):
    title: str
    description: str
    price: float
    sku: str


class ProductResponse(BaseModel):
    id: int
    title: str
    description: str
    price: float
    sku: str
    owner_id: int

    class Config:
        from_attributes = True


# Inicialização do FastAPI
app = FastAPI(title="Seller Intelligence AI")

# Configuração do CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Armazenamento de tokens em memória para desenvolvimento
TOKENS = {}
security = HTTPBearer()


# Funções Auxiliares
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials
    user_id = TOKENS.get(token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou sessão expirada.",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não encontrado.",
        )
    return user


# ==========================================
# Rotas de Autenticação
# ==========================================

@app.post("/api/v1/auth/register", status_code=201)
@app.post("/api/v1/auth/register/", status_code=201, include_in_schema=False)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    user_exists = db.query(User).filter(User.email == user_data.email).first()
    if user_exists:
        raise HTTPException(
            status_code=400, detail="Este e-mail já está cadastrado."
        )

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "Usuário criado com sucesso", "id": new_user.id}


@app.post("/api/v1/auth/login")
@app.post("/api/v1/auth/login/", include_in_schema=False)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    hashed = hash_password(user_data.password)
    user = (
        db.query(User)
        .filter(User.email == user_data.email, User.hashed_password == hashed)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=400, detail="E-mail ou senha incorretos."
        )

    token = secrets.token_hex(16)
    TOKENS[token] = user.id

    return {"token": token, "token_type": "bearer"}


# ==========================================
# Rotas de Produtos (Protegidas)
# ==========================================

@app.get("/api/v1/products", response_model=List[ProductResponse])
@app.get("/api/v1/products/", response_model=List[ProductResponse], include_in_schema=False)
def get_products(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return db.query(Product).filter(Product.owner_id == current_user.id).all()


@app.post("/api/v1/products", response_model=ProductResponse, status_code=201)
@app.post("/api/v1/products/", response_model=ProductResponse, status_code=201, include_in_schema=False)
def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_product = Product(
        title=product_data.title,
        description=product_data.description,
        price=product_data.price,
        sku=product_data.sku,
        owner_id=current_user.id,
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@app.put("/api/v1/products/{product_id}", response_model=ProductResponse)
@app.put("/api/v1/products/{product_id}/", response_model=ProductResponse, include_in_schema=False)
def update_product(
    product_id: int,
    product_data: ProductCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.owner_id == current_user.id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")

    product.title = product_data.title
    product.description = product_data.description
    product.price = product_data.price
    product.sku = product_data.sku

    db.commit()
    db.refresh(product)
    return product


@app.delete("/api/v1/products/{product_id}", status_code=204)
@app.delete("/api/v1/products/{product_id}/", status_code=204, include_in_schema=False)
def delete_product(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.owner_id == current_user.id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")

    db.delete(product)
    db.commit()
    return None


@app.post("/api/v1/products/{product_id}/generate-copy")
@app.post("/api/v1/products/{product_id}/generate-copy/", include_in_schema=False)
def generate_copy(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.owner_id == current_user.id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")

    copy_text = (
        f"Procurando por {product.title}? {product.description}. "
        f"Garanta já o seu por apenas R$ {product.price:.2f}! SKU: {product.sku}."
    )
    return {"copy": copy_text}


# Execução do servidor respeitando a porta definida pelo ambiente
if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)      