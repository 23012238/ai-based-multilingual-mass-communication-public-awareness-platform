import asyncio
from google import genai
from backend.app.config.settings import settings

async def list_models():
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    print("AIO Models dir:", dir(client.aio.models))
    print("Sync Models dir:", dir(client.models))
    try:
        models = client.models.list()
        for m in models:
            print(m.name)
    except Exception as e:
        print("Error with sync list():", e)

asyncio.run(list_models())
