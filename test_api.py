import asyncio
from pprint import pprint

from api import get_recipe_details


async def main():
    result = await get_recipe_details("borscht")
    pprint(result)


if __name__ == "__main__":
    asyncio.run(main())