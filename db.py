import json
import asyncio
from typing import List

from pydantic import BaseModel, Field, ConfigDict
from fastapi import HTTPException
from fastapi.responses import StreamingResponse

from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession  # ОРМ для скллайт
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


engine = create_async_engine('sqlite+aiosqlite:///catalog.db')

new_session = async_sessionmaker(engine, expire_on_commit=False)

with open('catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

async def get_session():
    async with new_session() as session:
        yield session

class Base(DeclarativeBase):
    pass

class ItemModel(Base):
    __tablename__ = 'items'

    id: Mapped[int] = mapped_column(primary_key=True)
    brand: Mapped[str]
    aroma: Mapped[str]
    weight: Mapped[int]
    price: Mapped[float]
    supplier: Mapped[str]

# SessionDep = Annotated[AsyncSession, Depends(get_session)]  Только для FastAPI

async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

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

async def load_data_to_db(data_list: List[ItemAddSchema], session: AsyncSession):   # Функция для загрузки из json, работает локально
    for item_list in data_list:
        new_item = ItemModel(
            brand=item_list.brand,
            aroma=item_list.aroma,
            weight=item_list.weight,
            price=item_list.price,
            supplier=item_list.supplier
        )
        session.add(new_item)
    await session.commit()

# Функция для ручки получения всех данных
async def get_all(session: AsyncSession):
    query = select(ItemModel)
    result = await session.execute(query)
    return result.scalars().all()

async def get_item(session: AsyncSession, item_id: int):
    query = select(ItemModel).where(ItemModel.id == item_id)
    result = await session.execute(query)
    return result.scalars().first()

async def add_item(session: AsyncSession, item: ItemAddSchema):
    new_item = ItemModel(
        brand=item.brand,
        aroma=item.aroma,
        weight=item.weight,
        price=item.price,
        supplier=item.supplier
    )
    session.add(new_item)
    await session.commit()

async def delete_item(session: AsyncSession, item_id: int):
    query = select(ItemModel).where(ItemModel.id == item_id)
    result = await session.execute(query)
    item = result.scalars().first()
    if item:
        await session.delete(item)
        await session.commit()
        return True
    return False

async def update_item(session: AsyncSession, item_id: int, **updates):
    query = select(ItemModel).where(ItemModel.id == item_id)
    result = await session.execute(query)
    item = result.scalars().first()
    if not item:
        raise HTTPException(status_code=404, detail='Item not found')

    before_states = {col.name: getattr(item, col.name) for col in item.__table__.columns}

    for key, value in updates.items():
        setattr(item, key, value)
    await session.commit()

    after_states = {col.name: getattr(item, col.name) for col in item.__table__.columns}

    return before_states, after_states

async def export_products(session: AsyncSession, format: str = 'compact'):
    try:
        query = select(ItemModel)
        result = await session.execute(query)
        items = result.scalars().all()

        if not items:
            raise HTTPException(status_code=404, detail='Item not found')

        items_dict = []
        for item in items:
            item_dict = {
                "id": item.id,
                "brand": item.brand,
                "aroma": item.aroma,
                "weight": item.weight,
                "price": float(item.price),
                "supplier": item.supplier
            }
            items_dict.append(item_dict)

        export_data = {
            "total": len(items),
            "data": items_dict,
        }

        if format == 'compact':
            json_str = json.dumps(export_data, ensure_ascii=False)
        else:
            json_str = json.dumps(export_data, ensure_ascii=False, indent=2)

        headers = {
            'Content-Disposition': 'attachment; filename="catalog.json"',
            'Content-Type': 'application/json',
        }

        return StreamingResponse(
            iter([json_str.encode('utf-8')]),
            media_type='application/json',
            headers=headers,
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f'Export error: {str(e)}')
        raise HTTPException(
            status_code=500,
            detail=f'Export error: {str(e)}',
        )



async def main():
    # await setup_database()    # Если нет таблицы запустить один раз
    async with new_session() as session:
        try:
            data_list = [ItemAddSchema(**item) for item in catalog]
            await load_data_to_db(data_list, session)
            print('Загрузка прошла успешно')
        except Exception as e:
            print(f'Возникла ошибка: {e}')

if __name__ == '__main__':
    asyncio.run(main())