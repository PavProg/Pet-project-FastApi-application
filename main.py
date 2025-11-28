from typing import Annotated, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from fastapi import FastAPI, Depends, HTTPException, APIRouter
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from db import get_all, get_item, add_item, delete_item, update_item, export_products

app = FastAPI()

router = APIRouter(
    prefix="/products",
    tags=["API для каталога"]
)

engine = create_async_engine('sqlite+aiosqlite:///catalog.db')  # Создание движка БД

new_session = async_sessionmaker(engine, expire_on_commit=False)    # Создание сессии

class ItemAddSchema(BaseModel):
    brand: str = Field(validation_alias='Бренд')
    aroma: str = Field(validation_alias='Аромат')
    weight: int = Field(validation_alias='Гр')
    price: float = Field(validation_alias='Стоимость')
    supplier: str = Field(validation_alias='Поставщик')

    model_config = ConfigDict(
        populate_by_name=True,  # Разрешает создание модели по имени поля или по alias
        validate_assignment=True
    )

class UpdateResponseSchema(BaseModel):
    before: Dict[str, Any]
    after: Dict[str, Any]

async def get_session():       # Генератор сессии
    async with new_session() as session:
        yield session

SessionDep = Annotated[AsyncSession, Depends(get_session)]

@router.get('/products', summary="Получение всего содержимого БД")
async def get_products(session: SessionDep):
    result = await get_all(session)
    return result

@router.get('/products/{product_id}', summary="Получения товара по ID")
async def get_product(session: SessionDep, product_id: int):
    result = await get_item(session, product_id)
    return result

@router.put('/products/{product_id}/changes', response_model=UpdateResponseSchema, summary="Изменить конкретный элемент БД")
async def changes_products(product_id: int, updates: Dict[str, Any], session: SessionDep):
    try:
        before, after = await update_item(session, product_id, **updates)
        return UpdateResponseSchema(before=before, after=after)
    except HTTPException as e:
        return e

@router.put('/products/export', summary="Экспортировать БД в формате json")
async def get_products_export(session: SessionDep, format: str = 'compact'):
    return await export_products(session, format)

@router.post('/products', summary="Добавить новый продукт в базу")
async def add_product(session: SessionDep, item: ItemAddSchema):
    await add_item(session, item)
    return {'ok': True}

@router.delete('/products/{product_id}', summary="Удалить конкретный элемент БД")
async def delete_product(session: SessionDep, product_id: int):
    if delete_item(session, product_id):
        return {'ok': True}
    raise HTTPException(status_code=404, detail='Item not found')

app.include_router(router)