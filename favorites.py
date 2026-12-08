
import json
import os


FILE_NAME = "favorites.json"


def load_favorites():
    if not os.path.exists(FILE_NAME):
        return {}

    with open(FILE_NAME, "r", encoding="utf-8") as file:
        return json.load(file)


def save_favorites(favorites):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(favorites, file, ensure_ascii=False, indent=4)


def add_favorite(user_id, recipe):
    favorites = load_favorites()
    user_id = str(user_id)
    recipe_id = recipe.get("id", recipe.get("ID"))

    if user_id not in favorites:
        favorites[user_id] = []

    for saved_recipe in favorites[user_id]:
        saved_id = saved_recipe.get("id", saved_recipe.get("ID"))

        if saved_id == recipe_id:
            return False

    favorites[user_id].append(recipe)
    save_favorites(favorites)
    return True


def get_favorites(user_id):
    favorites = load_favorites()
    return favorites.get(str(user_id), [])
def clear_favorites(user_id):
    favorites = load_favorites()
    user_id = str(user_id)

    if user_id not in favorites or not favorites[user_id]:
        return False

    favorites[user_id] = []
    save_favorites(favorites)
    return True