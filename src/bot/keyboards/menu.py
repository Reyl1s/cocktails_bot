from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from src.bot.utils.menu_data import get_menu

def get_menu_buttons():
    """Creates a keyboard with menu buttons"""
    menu_data = get_menu()
    buttons = []
    
    for cocktail_id, cocktail in menu_data.items():
        if cocktail["is_enabled"]:
            buttons.append([
                InlineKeyboardButton(
                    f"{cocktail['name']} - {cocktail['price']} baht",
                    callback_data=f"cocktail_{cocktail_id}"
                )
            ])
    
    return InlineKeyboardMarkup(buttons)

def get_order_buttons():
    """Creates a keyboard for ordering"""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Change order", callback_data="change_order"),
            InlineKeyboardButton("Cancel order", callback_data="cancel_order")
        ]
    ])

def get_ready_button(user_id: int):
    """Creates a button to confirm the order is ready"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Ready", callback_data=f"ready:{user_id}")]
    ]) 