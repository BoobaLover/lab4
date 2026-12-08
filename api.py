
import aiohttp


API_URL = "https://racion.app/api/recipes"


async def search_recipes(query):
    params = {
        "q": query,
        "country": "RU",
        "lang": "ru",
        "limit": 5
    }

    timeout = aiohttp.ClientTimeout(total=30)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(API_URL, params=params) as response:
            response.raise_for_status()
            return await response.json()


async def get_recipe_details(recipe_id):
    params = {
        "country": "RU",
        "lang": "ru"
    }

    timeout = aiohttp.ClientTimeout(total=30)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(
            f"{API_URL}/{recipe_id}",
            params=params
        ) as response:
            response.raise_for_status()
            return await response.json()
