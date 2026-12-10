import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import asyncio
from backend.app.services.compliance_service import compliance_service
from backend.app.config.settings import settings

async def main():
    print(f"Using model: {compliance_service.model_name}")
    print(f"API Key present: {bool(compliance_service.api_key)}")
    try:
        res = await compliance_service.run_compliance_check(
            content="test content",
            campaign_type="email",
            audience="test"
        )
        print("Result:", res)
    except Exception as e:
        import traceback
        traceback.print_exc()

asyncio.run(main())
