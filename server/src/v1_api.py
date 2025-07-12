import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from dotenv import load_dotenv

from prisma_client import prisma
from messages_crud import router as messages_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv()
    await prisma.connect()

    yield

    await prisma.disconnect()

def create_app() -> FastAPI:
    app = FastAPI(
        title="Inbox AI Server",
        version="0.1.0",
        lifespan=lifespan
    )

    app.include_router(messages_router)
    return app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "v1_api:create_app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        reload=True,
    )
