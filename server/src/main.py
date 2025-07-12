import asyncio
import logging
import os
import signal
import sys
import traceback
from typing import Optional

import uvicorn
from dotenv import load_dotenv

from integrations.telegram.bot_runner import BotRunner
from integrations.gmail.gmail_watcher import GmailWatcher
from v1_api import create_app

logging.basicConfig(
    format='%(asctime)s - [%(name)s] - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class InboxAIServer:
    def __init__(self):
        self.bot_runner: Optional[BotRunner] = None
        self.gmail_watcher: Optional[GmailWatcher] = None
        self.shutdown_event = asyncio.Event()
        self.tasks = []

    def _setup_signal_handlers(self):
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, initiating shutdown...")
            self.shutdown_event.set()

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    def _validate_environment(self):
        required_vars = [
            "DATABASE_URL",
            "TELEGRAM_BOT_TOKEN",
            "OPENAI_API_KEY"
        ]

        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)

        if missing_vars:
            logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
            return False

        return True

    async def _run_telegram_bot(self):
        try:
            logger.info("Starting Telegram bot service...")
            self.bot_runner = BotRunner()
            await self.bot_runner.run()
        except Exception as e:
            logger.error(f"Telegram bot service failed: {e}")
            logger.error(traceback.format_exc())
            self.shutdown_event.set()

    async def _run_gmail_watcher(self):
        try:
            logger.info("Starting Gmail watcher service...")
            self.gmail_watcher = GmailWatcher()
            await self.gmail_watcher.watch_for_new_emails()
        except Exception as e:
            logger.error(f"Gmail watcher service failed: {e}")
            logger.error(traceback.format_exc())
            self.shutdown_event.set()

    async def _run_fastapi_server(self):
        try:
            app = create_app()

            config = uvicorn.Config(
                app,
                host="0.0.0.0",
                port=int(os.getenv("PORT", "8000")),
                log_level="info",
                access_log=True
            )

            server = uvicorn.Server(config)
            await server.serve()

        except Exception as e:
            logger.error(f"FastAPI server failed: {e}")
            logger.error(traceback.format_exc())
            self.shutdown_event.set()

    async def _shutdown_services(self):
        logger.info("Shutting down all services...")

        for task in self.tasks:
            if not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

        if self.bot_runner and self.bot_runner.bot:
            try:
                await self.bot_runner.bot.stop()
            except Exception as e:
                logger.error(f"Error stopping telegram bot: {e}")

        logger.info("All services shutdown complete")

    async def run(self):
        load_dotenv()

        if not self._validate_environment():
            return 1

        self._setup_signal_handlers()

        try:
            telegram_task = asyncio.create_task(self._run_telegram_bot())
            gmail_task = asyncio.create_task(self._run_gmail_watcher())
            fastapi_task = asyncio.create_task(self._run_fastapi_server())

            self.tasks = [telegram_task, gmail_task, fastapi_task]

            shutdown_task = asyncio.create_task(self.shutdown_event.wait())

            done, pending = await asyncio.wait(
                [telegram_task, gmail_task, fastapi_task, shutdown_task],
                return_when=asyncio.FIRST_COMPLETED
            )

            for task in pending:
                task.cancel()

            if self.shutdown_event.is_set():
                logger.info("Shutdown requested by signal")
            else:
                for task in done:
                    if task in self.tasks and task.done():
                        try:
                            await task
                        except Exception as e:
                            logger.error(f"Service task failed: {e}")

            await self._shutdown_services()
            return 0

        except Exception as e:
            logger.error(traceback.format_exc())
            await self._shutdown_services()
            return 1


async def main():
    server = InboxAIServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())
