import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# 1. Configuração do Banco de Dados SQLite
BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = f"sqlite:///{BASE_DIR}/sql_app.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Modelos ORM (Tabelas do Banco: Users e Products)
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String)
    price = Column(Float, nullable=False)
    sku = Column(String)
    created_at = Column(String)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)

# Cria as tabelas automaticamente no banco
Base.metadata.create_all(bind=engine)

# 3. Inicialização da API FastAPI
app = FastAPI(title="Seller Intelligence AI")

security = HTTPBearer()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    token = credentials.credentials
    try:
        parts = token.split("-")
        user_id = int(parts[1])
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="Usuário não encontrado.")
        return user
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticação inválido ou ausente."
        )

# 4. Schemas Pydantic
class AuthSchema(BaseModel):
    email: str
    password: str

class ForgotPasswordSchema(BaseModel):
    email: str

class ProductCreateSchema(BaseModel):
    title: str
    description: str
    price: float
    sku: str

class ProductUpdateSchema(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    sku: Optional[str] = None

# 5. Rotas da API

@app.get("/api/v1/")
def read_root():
    return {"message": "Seller Intelligence AI rodando com sucesso!"}

# --- Rotas de Autenticação ---

@app.post("/api/v1/auth/register", status_code=status.HTTP_201_CREATED)
def register(data: AuthSchema, db: Session = Depends(get_db)):
    user_exists = db.query(User).filter(User.email == data.email).first()
    if user_exists:
        raise HTTPException(status_code=400, detail="Este e-mail já está cadastrado.")

    new_user = User(
        email=data.email,
        hashed_password=hash_password(data.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "Usuário criado com sucesso!"}

@app.post("/api/v1/auth/login")
def login(data: AuthSchema, db: Session = Depends(get_db)):
    hashed = hash_password(data.password)
    user = db.query(User).filter(User.email == data.email, User.hashed_password == hashed).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos."
        )

    return {
        "access_token": f"token-{user.id}-{user.email}",
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email}
    }

@app.post("/api/v1/auth/forgot-password")
def forgot_password(data: ForgotPasswordSchema, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="E-mail não encontrado no sistema.")
    
    return {"message": "Instruções para redefinição de senha foram enviadas ao seu e-mail."}

# --- Rotas de Produtos ---

@app.get("/api/v1/products")
def list_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Product).filter(Product.owner_id == current_user.id).order_by(Product.id.desc()).all()

@app.post("/api/v1/products", status_code=status.HTTP_201_CREATED)
def create_product(
    product: ProductCreateSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_prod = Product(
        title=product.title,
        description=product.description,
        price=product.price,
        sku=product.sku,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        owner_id=current_user.id
    )
    db.add(new_prod)
    db.commit()
    db.refresh(new_prod)
    return new_prod

@app.put("/api/v1/products/{product_id}")
def update_product(
    product_id: int,
    product_data: ProductUpdateSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(Product.id == product_id, Product.owner_id == current_user.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado ou não pertence a este usuário.")

    if product_data.title is not None:
        product.title = product_data.title
    if product_data.description is not None:
        product.description = product_data.description
    if product_data.price is not None:
        product.price = product_data.price
    if product_data.sku is not None:
        product.sku = product_data.sku

    db.commit()
    db.refresh(product)
    return product

@app.delete("/api/v1/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(Product.id == product_id, Product.owner_id == current_user.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado ou não pertence a este usuário.")

    db.delete(product)
    db.commit()
    return None

@app.post("/api/v1/products/{product_id}/generate-copy")
def generate_copy(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(Product.id == product_id, Product.owner_id == current_user.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    
    generated_text = (
        f"OFERTA IMPERDÍVEL: {product.title.upper()}\n\n"
        f"Garanta o seu por apenas R$ {product.price:.2f}!\n\n"
        f"Detalhes: {product.description}\n"
        f"SKU: {product.sku}\n\n"
        f"Clique no link e compre agora antes que acabe o estoque!"
    )
    return {"copy": generated_text} 