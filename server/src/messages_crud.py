import traceback
from typing import List, Optional, Literal
from datetime import datetime

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from prisma_client import prisma

router = APIRouter()

class Message(BaseModel):
    id: int
    source: str
    content: str
    category: str
    entities: List[str]
    created_at: datetime
    updated_at: datetime

class MessagesResponse(BaseModel):
    messages: List[Message]

class CategoriesResponse(BaseModel):
    categories: List[str]

class SourcesResponse(BaseModel):
    sources: List[str]


async def preprocess_and_store_message(source: str, content: str, category: str, entities: list[str]) -> int:
    message = await prisma.message.create(
        data={
            "source": source,
            "content": content,
            "category": category,
            "entities": entities,
        }
    )
    return message.id


@router.get(
    "/v1/messages",
    response_model=MessagesResponse,
    summary="List messages",
    description="Get a list of messages, optionally filter by source, category and/or entities."
)
async def get_messages(
    source: Optional[str] = Query(
        None, title="Source filter", description="Return only messages from this source"
    ),
    category: Optional[str] = Query(
        None, title="Category filter", description="Return only messages in this category"
    ),
    entities: Optional[List[str]] = Query(
        None, title="Entities filter", description="Return only messages containing all of these entities"
    ),
    created_after: Optional[str] = Query(
        None, title="Created after filter", description="Return only messages created after this datetime (ISO format)"
    ),
    sort_by: Literal["created_at", "updated_at", "id", "source", "category"] = Query(
        "created_at", title="Sort column", description="Column to sort by"
    ),
    sort_order: Literal["asc", "desc"] = Query(
        "desc", title="Sort order", description="Sort order (ascending or descending)"
    )
):
    try:
        where = {}
        if source:
            where["source"] = source
        if category:
            where["category"] = category
        if entities:
            where["entities"] = {"has_every": entities}
        if created_after:
            try:
                created_after_dt = datetime.fromisoformat(created_after.replace('Z', '+00:00'))
                where["created_at"] = {"gte": created_after_dt}
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid datetime format for created_after. Use ISO format.")

        messages = await prisma.message.find_many(
            where=where,
            order={sort_by: sort_order},
        )
        messages_dict = [message.model_dump() for message in messages]
        return MessagesResponse(messages=messages_dict)

    except Exception:
        raise HTTPException(status_code=500, detail=traceback.format_exc())


@router.get(
    "/v1/categories",
    response_model=CategoriesResponse,
    summary="List categories",
    description="Get a list of unique message categories."
)
async def get_categories():
    try:
        raw = await prisma.message.find_many(
            distinct=["category"]
        )
        categories = sorted(item.category for item in raw)
        return CategoriesResponse(categories=categories)
    except Exception:
        raise HTTPException(status_code=500, detail=traceback.format_exc())


@router.get(
    "/v1/sources",
    response_model=SourcesResponse,
    summary="List sources",
    description="Get a list of unique message sources."
)
async def get_sources():
    try:
        raw = await prisma.message.find_many(
            distinct=["source"]
        )
        sources = sorted(item.source for item in raw)
        return SourcesResponse(sources=sources)
    except Exception:
        raise HTTPException(status_code=500, detail=traceback.format_exc())
