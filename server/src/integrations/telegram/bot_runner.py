import asyncio
import logging
import os
import signal
import sys
import traceback
from dotenv import load_dotenv

from integrations.telegram.telegram_bot import create_bot


logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class BotRunner:
    def __init__(self):
        self.bot = None
        self.running = False
        self.shutdown_event = asyncio.Event()

    def _setup_signal_handlers(self):
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, initiating shutdown...")
            self.shutdown_event.set()

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    def _validate_environment(self):
        required_vars = ["TELEGRAM_BOT_TOKEN", "DATABASE_URL"]
        missing_vars = []

        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)

        if missing_vars:
            logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
            return False

        return True

    async def run(self):
        logger.info("Starting InboxAI Telegram Bot Runner...")

        if not self._validate_environment():
            logger.error("Environment validation failed")
            return 1

        self._setup_signal_handlers()

        try:
            self.bot = create_bot()
            self.running = True

            bot_task = asyncio.create_task(self.bot.run())

            _done, pending = await asyncio.wait(
                [bot_task, asyncio.create_task(self.shutdown_event.wait())],
                return_when=asyncio.FIRST_COMPLETED
            )

            for task in pending:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

            if self.shutdown_event.is_set():
                logger.info("Shutting down bot...")
                if self.bot:
                    await self.bot.stop()

                try:
                    await bot_task
                except asyncio.CancelledError:
                    pass

            if bot_task.done() and not bot_task.cancelled():
                try:
                    await bot_task
                except Exception:
                    logger.error(f"Bot task failed: {traceback.format_exc()}")
                    return 1

            return 0

        except Exception:
            logger.error(f"Fatal error:\n{traceback.format_exc()}")
            return 1
        finally:
            self.running = False


async def main():
    load_dotenv()
    runner = BotRunner()
    exit_code = await runner.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    asyncio.run(main())
