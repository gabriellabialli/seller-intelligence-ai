from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Importação dos roteadores da API
from app.api import ai, auth, products

app = FastAPI(
    title="Seller Intelligence AI",
    version="1.0.0"
)

# Configuração de CORS (URLs permitidas para acessar a API)
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:8000",
    "http://localhost:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registro dos roteadores
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(products.router, prefix="/api/v1/products", tags=["Products"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["AI"])

@app.get("/")
def read_root():
    return {"status": "API online", "message": "Seller Intelligence AI rodando!"}