from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Importe os roteadores das suas rotas
from app.api import auth, products, ai 

app = FastAPI(
    title="Seller Intelligence AI",
    version="1.0.0"
)

# Configuração de CORS
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registro dos roteadores na aplicação
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(products.router, prefix="/api/v1/products", tags=["Products"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["AI"])

@app.get("/")
def read_root():
    return {"status": "API online", "message": "Seller Intelligence AI rodando!"}