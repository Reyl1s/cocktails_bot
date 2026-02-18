import logging
from functools import lru_cache
import os
from telegram import InputMediaPhoto
from src.bot.utils.menu_data import get_menu, is_cocktail_enabled
from src.config import IMAGES_DIR

logger = logging.getLogger(__name__)

def clear_image_cache():
    """Clear image cache"""
    get_cached_image.cache_clear()

@lru_cache(maxsize=32)
def get_cached_image(cocktail_id: str) -> str:
    """Return the path to the cocktail image"""
    if not is_cocktail_enabled(cocktail_id):
        return None
        
    image_path = os.path.join(IMAGES_DIR, f"{cocktail_id}.png")
    if os.path.exists(image_path):
        return image_path
    return None

def get_menu_text() -> str:
    """Return menu text"""
    menu_data = get_menu()
    text = "🍹 *Cocktail menu:*\n\n"
    
    for cocktail_id, cocktail in menu_data.items():
        if cocktail["is_enabled"]:
            text += f"*{cocktail_id}.* {cocktail['name']} - {cocktail['price']} baht\n"
            text += f"_{cocktail['description']}_\n\n"
    
    return text

def get_menu_media() -> list:
    """Return a list of menu media"""
    menu_data = get_menu()
    media = []
    
    for cocktail_id, cocktail in menu_data.items():
        if cocktail["is_enabled"]:
            try:
                image_path = get_cached_image(cocktail_id)
                if image_path:
                    with open(image_path, 'rb') as f:
                        media.append(InputMediaPhoto(
                            media=f,
                            caption=f"*{cocktail['name']}* - {cocktail['price']} baht\n_{cocktail['description']}_"
                        ))
            except Exception as e:
                logger.error(f"Error loading image for cocktail {cocktail_id}: {e}")
                continue
    
    return media 