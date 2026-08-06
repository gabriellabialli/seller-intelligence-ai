import asyncio
from app.models.product import Product


async def generate_product_copy(product: Product) -> dict:
    """
    Função de simulação (Mock) para gerar título e descrição otimizados
    sem precisar consumir créditos da API da OpenAI.
    """
    # Simula um pequeno atraso de processamento de 1 segundo (igual a uma API real)
    await asyncio.sleep(1)

    generated_title = f" [Ofertão] {product.title} - Alta Qualidade & Desempenho Excepcional"

    generated_description = (
        f"Procurando pelo melhor em desempenho? Conheça o **{product.title}**!\n\n"
        f" **Descrição do Produto:**\n{product.description}\n\n"
        f" **Por que escolher este modelo?**\n"
        f"- Custo-benefício imbatível por apenas R$ {product.price:.2f}\n"
        f"- Código SKU de identificação: {product.sku or 'N/A'}\n"
        f"- Qualidade testada e aprovada para uso diário e profissional.\n\n"
        f" Aproveite o preço especial e garanta o seu com envio rápido!"
    )

    return {
        "generated_title": generated_title,
        "generated_description": generated_description,
    }