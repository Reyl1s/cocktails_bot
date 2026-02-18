import json
import os
import logging
from typing import Dict, Any
from src.config import MENU_FILE

logger = logging.getLogger(__name__)

DEFAULT_MENU = {
    "1": {
        "name": "Gin and Tonic",
        "description": "A refreshing cocktail with the slightly bitter taste of gin balanced by the acidity of tonic. Light, invigorating, and perfect for hot days. Ingredients: gin, tonic, ice.",
        "price": 60,
        "is_enabled": 1
    },
    "2": {
        "name": "Electric lemonade",
        "description": "Bright and refreshing, with a sweet and sour lemon flavor, complemented by a slight carbonation and fruity notes. Ingredients: vodka, blue curaçao, lemon juice, Sprite, ice.",
        "price": 60,
        "is_enabled": 1
    },
    "3": {
        "name": "Pina Colada",
        "description": "A creamy tropical cocktail with exotic notes of pineapple and coconut, sweet and rich. Ingredients: rum, coconut milk, pineapple juice, ice.",
        "price": 60,
        "is_enabled": 1
    }
}

def validate_menu_data(menu_data: Dict[str, Any]) -> bool:
    """Validate menu data"""
    if not isinstance(menu_data, dict):
        return False
        
    required_fields = {"name", "description", "price", "is_enabled"}
    for cocktail_id, cocktail in menu_data.items():
        if not isinstance(cocktail, dict):
            return False
        if not all(field in cocktail for field in required_fields):
            return False
        if not isinstance(cocktail["price"], (int, float)):
            return False
        if not isinstance(cocktail["is_enabled"], (int, bool)):
            return False
            
    return True

def get_menu() -> Dict[str, Any]:
    """Load menu from a file or creates a new one"""
    try:
        if not os.path.exists(MENU_FILE):
            os.makedirs(os.path.dirname(MENU_FILE), exist_ok=True)
            with open(MENU_FILE, "w", encoding="utf-8") as f:
                json.dump(DEFAULT_MENU, f, ensure_ascii=False, indent=4)
            return DEFAULT_MENU.copy()
            
        with open(MENU_FILE, "r", encoding="utf-8") as f:
            menu_data = json.load(f)
            
        if not validate_menu_data(menu_data):
            logger.error("Invalid menu data format, using default menu")
            return DEFAULT_MENU.copy()
            
        return menu_data
    except Exception as e:
        logger.error(f"Error loading menu: {e}")
        return DEFAULT_MENU.copy()

def save_menu(menu_data: Dict[str, Any]) -> bool:
    """Save menu to a file"""
    try:
        if not validate_menu_data(menu_data):
            logger.error("Invalid menu data format")
            return False
            
        with open(MENU_FILE, "w", encoding="utf-8") as f:
            json.dump(menu_data, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        logger.error(f"Error saving menu: {e}")
        return False

def set_cocktail_enabled(cocktail_id: str, enabled: bool) -> bool:
    """Set cocktail enabled"""
    menu_data = get_menu()
    if cocktail_id not in menu_data:
        logger.error(f"Cocktail {cocktail_id} not found")
        return False
        
    menu_data[cocktail_id]["is_enabled"] = 1 if enabled else 0
    return save_menu(menu_data)

def is_cocktail_enabled(cocktail_id: str) -> bool:
    """Check is cocktail enabled"""
    menu_data = get_menu()
    if cocktail_id not in menu_data:
        logger.error(f"Cocktail {cocktail_id} not found")
        return False
        
    return bool(menu_data[cocktail_id]["is_enabled"]) 