from pydantic import BaseModel, Field


class HealthCheckResponse(BaseModel):
    status: str = Field(..., example="healthy", description="Status atual da aplicação")
    environment: str = Field(..., example="development", description="Ambiente de execução")
    version: str = Field(..., example="1.0.0", description="Versão atual do backend")