import logging
from telegram.ext import ApplicationBuilder
from src.config import TOKEN, LOGS_DIR
from src.bot.handlers.commands import register_commands
from src.bot.handlers.messages import register_messages
from src.bot.handlers.callbacks import register_callbacks

# Setting up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR, mode='a', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# Get a root logger
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Disable logging from other modules
logging.getLogger('httpx').setLevel(logging.WARNING)
logging.getLogger('telegram').setLevel(logging.WARNING)

def main():
    """The main function of launching bot"""
    app = ApplicationBuilder().token(TOKEN).build()

    # Register handlers
    register_commands(app)
    register_messages(app)
    register_callbacks(app)

    # Start bot
    logger.info("Bot has been started")
    app.run_polling()

if __name__ == "__main__":
    main() 