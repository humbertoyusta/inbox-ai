from prisma_client import prisma


async def preprocess_and_store_message(source: str, content: str, category: str, entities: list[str]) -> int:
    try:
        await prisma.connect()

        message = await prisma.message.create(
            data={
                "source": source,
                "content": content,
                "category": category,
                "entities": entities,
            }
        )

        return message.id
    finally:
        await prisma.disconnect()

