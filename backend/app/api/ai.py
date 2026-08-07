from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select


# Substitua a linha 6 por:
from app.api.deps import get_db
from app.models.product import Product
from app.services.ai_service import generate_product_copy

router = APIRouter()

@router.post("/generate/{product_id}")
async def generate_and_apply_copy(
    product_id: int, 
    db: AsyncSession = Depends(get_db)
):
    
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalars().first()

   
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produto com ID {product_id} não foi encontrado no banco de dados."
        )

    try:
       
        ai_data = await generate_product_copy(product.title, product.description)

        
        product.title = ai_data["title"]
        product.description = ai_data["description"]

      
        await db.commit()
        await db.refresh(product)

        return {
            "message": "Cópia gerada e aplicada com sucesso no produto!",
            "product": product
        }

    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao processar a requisição de IA: {str(e)}"
        )