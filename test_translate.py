import asyncio
import httpx

async def run():
    client = httpx.AsyncClient()
    resp = await client.post(
        'http://localhost:8000/api/v1/ai/translate',
        json={
            'campaign_id': 'ab6f298c-f00c-4a79-8ddf-aef43bae48db',
            'content': 'Hello',
            'source_language': 'en',
            'target_languages': ['te', 'hi', 'ta', 'kn', 'ml']
        },
        headers={'Authorization': 'Bearer demo-jwt-token-infosys-mass-comm-admin-123'},
        timeout=120.0
    )
    print(resp.status_code, resp.text)

asyncio.run(run())
