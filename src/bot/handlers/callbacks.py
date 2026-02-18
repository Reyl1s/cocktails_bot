import logging
import asyncio
from telegram import Update
from telegram.ext import ContextTypes, CallbackQueryHandler, Application
from src.bot.utils.database import load_users, save_users
from src.bot.utils.menu_data import get_menu, is_cocktail_enabled
from src.bot.keyboards.menu import get_menu_buttons, get_order_buttons, get_ready_button
from src.config import BARMAN_CHAT_ID, BUTTONS_TIMEOUT
from src.bot.handlers.commands import send_menu
import telegram.error

logger = logging.getLogger(__name__)

async def remove_buttons_after_delay(context: ContextTypes.DEFAULT_TYPE, user_id, message_id):
    """Removes buttons from the message after a delay"""
    await asyncio.sleep(BUTTONS_TIMEOUT)
    try:
        users = load_users()
        if user_id in users and users[user_id]["waiting"]:
            try:
                await context.bot.edit_message_reply_markup(
                    chat_id=user_id,
                    message_id=message_id,
                    reply_markup=None
                )
            except Exception as e:
                logger.warning(f"Unable to remove buttons in message {message_id}: {e}")
    except Exception as e:
        logger.error(f"Error removing buttons on a timer: {str(e)}", exc_info=True)

async def handle_cocktail_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cocktail selection handler"""
    query = update.callback_query
    try:
        await query.answer()
    except telegram.error.BadRequest as e:
        if "Query is too old" in str(e):
            logger.warning(f"Callback query expired: {e}")
            return
        raise

    user_id = query.from_user.id
    callback_data = query.data
    users = load_users()

    if user_id not in users:
        await query.edit_message_reply_markup(reply_markup=None)
        return await context.bot.send_message(
            chat_id=user_id,
            text="Please type /start"
        )

    if not callback_data.startswith("cocktail_"):
        logger.warning(f"Incorrect callback_data: {callback_data}")
        await query.edit_message_reply_markup(reply_markup=None)
        return await context.bot.send_message(
            chat_id=user_id,
            text="Sorry, an error occurred. Please try again."
        )

    cocktail_id = callback_data.split("_")[1]
    menu_data = get_menu()
    
    if cocktail_id not in menu_data:
        logger.warning(f"Cocktail {cocktail_id} not found")
        await query.edit_message_reply_markup(reply_markup=None)
        return await context.bot.send_message(
            chat_id=user_id,
            text="Sorry, an error occurred. Please try again."
        )
        
    # Check cocktail is available
    if not is_cocktail_enabled(cocktail_id):
        try:
            await query.answer("This cocktail is out of stock. Please choose another one.")
            await query.edit_message_reply_markup(reply_markup=None)
            await context.bot.send_message(
                chat_id=user_id,
                text=f"Sorry, we're out of cocktail {menu_data[cocktail_id]['name']}. Please choose another from the menu:"
            )
            await send_menu(update, context, user_id)
        except telegram.error.BadRequest as e:
            if "Query is too old" in str(e):
                logger.warning(f"Callback query expired: {e}")
                return
            raise
        return

    # Remove menu buttons
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except Exception as e:
        logger.warning(f"Failed to remove menu buttons: {e}")

    if users[user_id]["waiting"]:
        users[user_id]["current_order"] = cocktail_id
        cocktail_name = menu_data[cocktail_id]["name"]
        name = users[user_id]["name"]

        try:
            user_message = await context.bot.send_message(
                chat_id=user_id,
                text=f"Your order has been changed to: {cocktail_name} 🍹\nPlease wait while the cocktail is being prepared.",
                reply_markup=get_order_buttons()
            )
            users[user_id]["user_message_id"] = user_message.message_id
            asyncio.create_task(remove_buttons_after_delay(context, user_id, user_message.message_id))

            barman_message = await context.bot.send_message(
                chat_id=BARMAN_CHAT_ID,
                text=f"👨‍🍳 {name} changed the order to {cocktail_name}",
                reply_markup=get_ready_button(user_id)
            )
            users[user_id]["barman_message_id"] = barman_message.message_id
        except Exception as e:
            logger.error(f"Error sending messages: {e}")
            return

        save_users(users)
        return

    users[user_id]["waiting"] = True
    users[user_id]["current_order"] = cocktail_id
    cocktail_name = menu_data[cocktail_id]["name"]
    name = users[user_id]["name"]

    try:
        user_message = await context.bot.send_message(
            chat_id=user_id,
            text=f"You ordered: {cocktail_name} 🍹\nPlease wait while the cocktail is being prepared.",
            reply_markup=get_order_buttons()
        )
        users[user_id]["user_message_id"] = user_message.message_id
        asyncio.create_task(remove_buttons_after_delay(context, user_id, user_message.message_id))

        barman_message = await context.bot.send_message(
            chat_id=BARMAN_CHAT_ID,
            text=f"👨‍🍳 {name} ordered {cocktail_name}",
            reply_markup=get_ready_button(user_id)
        )
        users[user_id]["barman_message_id"] = barman_message.message_id
    except Exception as e:
        logger.error(f"Error sending messages: {e}")
        # Reset the state in case of an error
        users[user_id]["waiting"] = False
        users[user_id]["current_order"] = None
        users[user_id]["user_message_id"] = None
        users[user_id]["barman_message_id"] = None
        save_users(users)
        return

    save_users(users)

async def handle_ready_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """'Ready' button handler"""
    query = update.callback_query
    await query.answer()
    
    if query.from_user.id != BARMAN_CHAT_ID:
        await query.edit_message_reply_markup(reply_markup=None)
        return await context.bot.send_message(
            chat_id=query.from_user.id,
            text="You do not have permission to perform this action."
        )

    try:
        user_id = int(query.data.split(":")[1])
    except (IndexError, ValueError) as e:
        logger.error(f"Error parsing callback_data: {e}")
        await query.edit_message_reply_markup(reply_markup=None)
        return await context.bot.send_message(
            chat_id=BARMAN_CHAT_ID,
            text="An error occurred while processing your request."
        )

    users = load_users()
    menu_data = get_menu()
    
    if user_id not in users:
        await query.edit_message_reply_markup(reply_markup=None)
        return await context.bot.send_message(
            chat_id=BARMAN_CHAT_ID,
            text="Customer not found"
        )

    if not users[user_id]["waiting"]:
        await query.edit_message_reply_markup(reply_markup=None)
        return await context.bot.send_message(
            chat_id=BARMAN_CHAT_ID,
            text="The customer does not have an active order"
        )

    cocktail_id = users[user_id]["current_order"]
    if cocktail_id not in menu_data:
        await query.edit_message_reply_markup(reply_markup=None)
        return await context.bot.send_message(
            chat_id=BARMAN_CHAT_ID,
            text="The cocktail was not found"
        )

    # Remove messages
    try:
        if "user_message_id" in users[user_id]:
            await context.bot.delete_message(
                chat_id=user_id,
                message_id=users[user_id]["user_message_id"]
            )
    except Exception as e:
        logger.error(f"Error deleting user message: {e}")

    try:
        if "barman_message_id" in users[user_id]:
            await context.bot.delete_message(
                chat_id=BARMAN_CHAT_ID,
                message_id=users[user_id]["barman_message_id"]
            )
    except Exception as e:
        logger.error(f"Error deleting barman message: {e}")

    # Update order stats
    if "orders" not in users[user_id]:
        users[user_id]["orders"] = {}
    if cocktail_id not in users[user_id]["orders"]:
        users[user_id]["orders"][cocktail_id] = 0
    users[user_id]["orders"][cocktail_id] += 1

    # Reset order state
    users[user_id]["waiting"] = False
    users[user_id]["current_order"] = None
    users[user_id]["user_message_id"] = None
    users[user_id]["barman_message_id"] = None
    save_users(users)

    # Notify customer
    try:
        await context.bot.send_message(
            chat_id=user_id,
            text=f"Your {menu_data[cocktail_id]['name']} is ready! Bon appetit! 🍹"
        )
        # Send new menu
        await send_menu(update, context, user_id)
    except Exception as e:
        logger.error(f"Error notifying user {user_id}: {e}")

    # Уведомляем бармена
    await context.bot.send_message(
        chat_id=BARMAN_CHAT_ID,
        text=f"Order for {users[user_id]['name']} has been completed"
    )

async def handle_change_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """'Change order' button handler"""
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    users = load_users()
    
    if user_id not in users:
        return
    if not users[user_id]["waiting"]:
        return

    try:
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception as e:
            logger.warning(f"Unable to remove buttons from message: {e}")

        if "barman_message_id" in users[user_id]:
            try:
                await context.bot.edit_message_reply_markup(
                    chat_id=BARMAN_CHAT_ID,
                    message_id=users[user_id]["barman_message_id"],
                    reply_markup=None
                )
            except Exception as e:
                logger.warning(f"Unable to remove bartender's button: {e}")

        await context.bot.send_message(
            chat_id=user_id,
            text="Please choose a new cocktail:",
            reply_markup=get_menu_buttons()
        )
    except Exception as e:
        logger.error(f"Error when changing order: {str(e)}", exc_info=True)
        await context.bot.send_message(
            chat_id=user_id,
            text="There was an error editing your order. Please try again."
        )

async def handle_cancel_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """'Cancel order' button handler"""
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    users = load_users()

    if user_id not in users:
        return
    if not users[user_id]["waiting"]:
        return

    try:
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception as e:
            logger.warning(f"Unable to remove buttons from message: {e}")

        if "barman_message_id" in users[user_id]:
            try:
                await context.bot.edit_message_reply_markup(
                    chat_id=BARMAN_CHAT_ID,
                    message_id=users[user_id]["barman_message_id"],
                    reply_markup=None
                )
            except Exception as e:
                logger.warning(f"Unable to remove bartender's button: {e}")

        users[user_id]["waiting"] = False
        users[user_id]["current_order"] = None
        save_users(users)

        await context.bot.send_message(
            chat_id=user_id,
            text="Your order has been cancelled. You can place a new order.",
        )
        await send_menu(update, context, user_id)

        await context.bot.send_message(
            chat_id=BARMAN_CHAT_ID,
            text=f"👨‍🍳 {users[user_id]['name']} cancelled order."
        )
    except Exception as e:
        logger.error(f"Error when cancelling order: {str(e)}", exc_info=True)
        await context.bot.send_message(
            chat_id=user_id,
            text="There was an error cancelling your order. Please try again."
        )

def register_callbacks(app: Application):
    """Registers callbacks"""
    app.add_handler(CallbackQueryHandler(handle_ready_button, pattern=r"^ready:\d+$"))
    app.add_handler(CallbackQueryHandler(handle_change_order, pattern=r"^change_order$"))
    app.add_handler(CallbackQueryHandler(handle_cancel_order, pattern=r"^cancel_order$"))
    app.add_handler(CallbackQueryHandler(handle_cocktail_selection)) 