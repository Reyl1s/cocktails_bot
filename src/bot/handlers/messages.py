import logging
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters, Application
from src.bot.utils.database import load_users, save_users
from src.bot.handlers.commands import send_menu

logger = logging.getLogger(__name__)

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Text messages handler"""
    user_id = update.effective_user.id
    users = load_users()

    if user_id not in users:
        return await update.message.reply_text("Please type /start")

    if users[user_id]["name"] is None:
        name = update.message.text.strip()
        users[user_id]["name"] = name
        save_users(users)
        await send_menu(update, context, user_id)
    elif users[user_id]["waiting"]:
        await update.message.reply_text("Please wait, the cocktail is still being prepared 🍹")
    else:
        await update.message.reply_text("To place a new order, click a button 👇")

async def handle_unknown_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Unknown messahes handler"""
    await update.message.reply_text(
        "Sorry, I can only handle text messages. "
        "Please type /start"
    )

def register_messages(app: Application):
    """Register messages handlers"""
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    app.add_handler(MessageHandler(filters.ALL & ~filters.TEXT & ~filters.COMMAND, handle_unknown_message)) 