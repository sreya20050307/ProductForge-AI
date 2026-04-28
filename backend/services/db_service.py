import aiosqlite
import json
from typing import List, Dict, Any
from ..models import ProductInput

async def save_product(db: aiosqlite.Connection, product: ProductInput) -> int:
    cursor = await db.execute(
        "INSERT INTO products (name, category, features, specs, keywords) VALUES (?, ?, ?, ?, ?)",
        (
            product.name,
            product.category,
            json.dumps(product.features),
            json.dumps(product.specs),
            json.dumps(product.keywords)
        )
    )
    await db.commit()
    return cursor.lastrowid

async def save_generated_content(db: aiosqlite.Connection, product_id: int, content_type: str, content: str, tone: str = None, language: str = "English"):
    await db.execute(
        "INSERT INTO generated_content (product_id, type, content, tone, language) VALUES (?, ?, ?, ?, ?)",
        (product_id, content_type, content, tone, language)
    )
    await db.commit()

async def get_all_history(db: aiosqlite.Connection) -> List[Dict[str, Any]]:
    async with db.execute("SELECT * FROM products ORDER BY created_at DESC") as cursor:
        return await cursor.fetchall()

async def get_product_details(db: aiosqlite.Connection, product_id: int) -> Dict[str, Any]:
    async with db.execute("SELECT * FROM products WHERE id = ?", (product_id,)) as cursor:
        product = await cursor.fetchone()
        if not product:
            return None
        
        async with db.execute("SELECT * FROM generated_content WHERE product_id = ?", (product_id,)) as content_cursor:
            content = await content_cursor.fetchall()
            
        return {
            "product": dict(product),
            "content": [dict(c) for c in content]
        }

async def delete_history_item(db: aiosqlite.Connection, product_id: int):
    await db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    await db.commit()
