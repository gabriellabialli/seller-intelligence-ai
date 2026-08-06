from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database.session import get_db
from app.models.product import Product
from app.services.ai_service import generate_product_copy

router = APIRouter()


@router.post("/generate/{product_id}")
async def generate_and_apply_copy(
    product_id: int,
    db: AsyncSession = Depends(get_db),
):
    # 1. Buscar o produto no banco de dados pelo ID
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalars().first()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado.",
        )

    # 2. Gerar o título e a descrição com o serviço de IA (Mock)
    ai_copy = await generate_product_copy(product)

    # 3. Atualizar os campos do produto no banco com a sugestão da IA
    product.title = ai_copy["generated_title"]
    product.description = ai_copy["generated_description"]

    # 4. Salvar as alterações no SQLite
    db.add(product)
    await db.commit()
    await db.refresh(product)

    return {
        "message": "Cópia gerada e aplicada com sucesso no produto!",
        "product": product,
    }