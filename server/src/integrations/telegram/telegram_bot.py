import asyncio
import logging
import os
import traceback
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from messages_crud import preprocess_and_store_message
from preprocessor_voice import process_and_store_voice


logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class TelegramBot:
    def __init__(self, token: str):
        self.token = token
        self.application = Application.builder().token(token).build()
        self._setup_handlers()
        self._running = False
        self._stop_event = asyncio.Event()

    def _setup_handlers(self):
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text_message))
        self.application.add_handler(MessageHandler(filters.VOICE, self.handle_voice_message))
        self.application.add_handler(MessageHandler(~filters.TEXT & ~filters.COMMAND & ~filters.VOICE, self.handle_unsupported_format_message))

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        welcome_message = (
            "Welcome to InboxAI Bot! 🤖\n\n"
            "Send me text messages or voice messages and I'll store them in InboxAI.\n"
        )
        await update.message.reply_text(welcome_message)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_message = (
            "InboxAI Bot Commands:\n\n"
            "/start - Welcome message\n"
            "/help - Show this help message\n\n"
            "Send text messages or voice messages to store them in InboxAI!"
        )
        await update.message.reply_text(help_message)

    async def handle_text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            message_text = update.message.text
            user_info = update.effective_user
            enhanced_content = f"From: {user_info.username or user_info.first_name} (ID: {user_info.id})\n{message_text}"

            await preprocess_and_store_message(source="TELEGRAM", content=enhanced_content)
            await update.message.reply_text("Message stored successfully in InboxAI! ✅")

        except Exception as e:
            logger.error(f"Error processing message: {traceback.format_exc()}")
            await update.message.reply_text(
                "Sorry, there was an error processing your message. Please try again later."
            )

    async def handle_voice_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            voice = update.message.voice
            if not voice:
                logger.error("No voice message found.")
                return

            file_obj = await context.bot.get_file(voice.file_id)
            file_bytes = await file_obj.download_as_bytearray()

            message_id = await process_and_store_voice(
                source="TELEGRAM",
                file_bytes=file_bytes,
            )

            await update.message.reply_text(
                f"Voice message transcribed and stored successfully!"
            )

        except Exception:
            logger.error(f"Error processing voice message:\n{traceback.format_exc()}")
            await update.message.reply_text(
                "Sorry, there was an error processing your voice message. Please try again later."
            )

    async def handle_unsupported_format_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("Sorry, unsupported message type, only text and voice are supported for now.")

    async def run(self):
        logger.info("Starting InboxAI Telegram Bot...")
        try:
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling(drop_pending_updates=True)
            self._running = True
            await self._stop_event.wait()
        except Exception as e:
            logger.error(f"Error running bot: {traceback.format_exc()}")
            raise
        finally:
            self._running = False

    async def stop(self):
        logger.info("Stopping InboxAI Telegram Bot...")
        try:
            self._stop_event.set()
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
        except Exception:
            logger.error(f"Error stopping bot: {traceback.format_exc()}")
            raise


def create_bot(token: str = None) -> TelegramBot:
    if token is None:
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")
    return TelegramBot(token)
