import logging
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler, Application
from src.bot.utils.database import load_users, save_users, create_user
from src.bot.utils.menu import get_menu_text, get_menu_media, clear_image_cache
from src.bot.utils.menu_data import get_menu, set_cocktail_enabled
from src.bot.keyboards.menu import get_menu_buttons
from src.config import MAX_MEDIA_GROUP_SIZE, BARMAN_CHAT_ID

logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/start handler"""
    user_id = update.effective_user.id
    users = load_users()
    
    if user_id in users:
        if not users[user_id]["waiting"]:
            await send_menu(update, context, user_id)
        else:
            await update.message.reply_text("Please wait, your cocktail is still being prepared 🍹")
    else:
        users[user_id] = create_user()
        save_users(users)
        logger.info(f"New customer {user_id} added")
        await update.message.reply_text("Hello! What is your name?")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show orders stats"""
    if update.effective_chat.id != BARMAN_CHAT_ID:
        await update.message.reply_text("This command is only available to the bartender")
        return

    users = load_users()
    menu_data = get_menu()
    text = "📊 Orders stats:\n\n"
    
    for uid, info in users.items():
        if info["name"]:
            user_sum = 0
            text += f"👤 {info['name']}:\n"
            total_orders = sum(info["orders"].values()) if "orders" in info else 0
            text += f"Total orders: {total_orders}\n"
            if "orders" in info and info["orders"]:
                text += "Ordered cocktails:\n"
                for cocktail_id, count in info["orders"].items():
                    if cocktail_id in menu_data:
                        cocktail_name = menu_data[cocktail_id]["name"]
                        cocktail_price = menu_data[cocktail_id]["price"]
                        cocktail_sum = cocktail_price * count
                        user_sum += cocktail_sum
                        text += f"  - {cocktail_name}: {count} ({cocktail_sum} baht)\n"
            text += f"Total order amount: {user_sum} baht\n\n"

    await update.message.reply_text(text)

async def send_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int):
    """Send menu to customer"""
    try:
        media_group = get_menu_media()
        menu_text = get_menu_text()
        
        if media_group:
            # Send media group without common caption
            await context.bot.send_media_group(
                chat_id=user_id,
                media=media_group[:MAX_MEDIA_GROUP_SIZE]
            )
            # Send menu text in separate message
            await context.bot.send_message(
                chat_id=user_id,
                text=menu_text,
                parse_mode="Markdown"
            )
        else:
            await context.bot.send_message(
                chat_id=user_id,
                text=menu_text,
                parse_mode="Markdown"
            )
        
        await context.bot.send_message(
            chat_id=user_id,
            text="Please choose a cocktail:",
            reply_markup=get_menu_buttons()
        )
    except Exception as e:
        logger.error(f"Error sending menu: {str(e)}", exc_info=True)
        await context.bot.send_message(
            chat_id=user_id,
            text="Sorry, there was an error sending the menu. Please try again later."
        )

async def delete_cocktail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remove cocktail from menu"""
    if update.effective_chat.id != BARMAN_CHAT_ID:
        await update.message.reply_text("This command is only available to the bartender")
        return

    cocktail_id = context.args[0]
    menu_data = get_menu()
    
    if cocktail_id not in menu_data:
        await update.message.reply_text(f"Cocktail with id {cocktail_id} not found")
        return

    if not set_cocktail_enabled(cocktail_id, False):
        await update.message.reply_text("There was an error deleting the cocktail.")
        return

    clear_image_cache()
    
    # Cancel active orders for this cocktail
    users = load_users()
    for user_id, user_data in users.items():
        if user_data["waiting"] and user_data["current_order"] == cocktail_id:
            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=f"Sorry, we're out of cocktail {menu_data[cocktail_id]['name']}. Please choose another from the menu:"
                )
                await send_menu(update, context, user_id)
                
                # Delete order messages
                if "user_message_id" in user_data:
                    try:
                        await context.bot.delete_message(
                            chat_id=user_id,
                            message_id=user_data["user_message_id"]
                        )
                    except Exception as e:
                        logger.error(f"Error deleting user message: {e}")
                        
                if "barman_message_id" in user_data:
                    try:
                        await context.bot.delete_message(
                            chat_id=BARMAN_CHAT_ID,
                            message_id=user_data["barman_message_id"]
                        )
                    except Exception as e:
                        logger.error(f"Error deleting barman message: {e}")
                
                user_data["waiting"] = False
                user_data["current_order"] = None
                user_data["user_message_id"] = None
                user_data["barman_message_id"] = None
            except Exception as e:
                logger.error(f"Error notifying user {user_id}: {e}")
                continue

    save_users(users)
    await update.message.reply_text(f"Cocktail {menu_data[cocktail_id]['name']} has been removed from the menu")

def register_commands(app: Application):
    """Register commands"""
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("delete", delete_cocktail)) 