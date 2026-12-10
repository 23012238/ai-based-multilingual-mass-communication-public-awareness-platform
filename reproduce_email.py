import asyncio
import logging
from backend.app.services.channel_service import EmailChannelService

logging.basicConfig(level=logging.INFO)

def run_test():
    try:
        service = EmailChannelService()
        print("Sending email...")
        service.send("test@example.com", "Subject Test", "<b>Html content</b>", "Plain text")
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Caught exception: {e}")

if __name__ == "__main__":
    run_test()
