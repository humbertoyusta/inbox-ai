import os
import tempfile
import asyncio
import logging
import traceback
from openai import AsyncOpenAI
from messages_crud import preprocess_and_store_message


logger = logging.getLogger(__name__)
client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


async def transcribe_audio_file(file_path: str) -> str:
    try:
        with open(file_path, "rb") as audio_file:
            transcription = await client.audio.transcriptions.create(
                model="gpt-4o-mini-transcribe",
                file=audio_file,
                response_format="text",
            )
        return transcription.strip()
    except Exception:
        logger.error(f"OpenAI transcription failed:\n{traceback.format_exc()}")
        raise


async def process_and_store_voice(source: str, file_bytes: bytes) -> int:
    temp_file = None
    try:
        temp_file = tempfile.NamedTemporaryFile(suffix=".ogg", delete=False)
        temp_file.write(file_bytes)
        temp_file.flush()
        temp_file.close()

        transcribed_text = await transcribe_audio_file(temp_file.name)

        if not transcribed_text:
            transcribed_text = "[No speech detected]"

        message_id = await preprocess_and_store_message(
            source=source,
            content=transcribed_text,
        )
        return message_id

    except Exception:
        logger.error(f"Error processing voice message: {traceback.format_exc()}")
        raise
    finally:
        if temp_file and os.path.exists(temp_file.name):
            try:
                os.unlink(temp_file.name)
            except OSError as e:
                logger.warning(f"Could not delete temporary file {temp_file.name}: {e}")
