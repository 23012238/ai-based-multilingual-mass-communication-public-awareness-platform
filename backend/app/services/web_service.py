import logging
from backend.app.services.channel_service import ChannelService

logger = logging.getLogger(__name__)

class WebChannelService(ChannelService):
    """
    Web Broadcast channel service.
    Simulates sending messages to connected browser clients via WebSockets or SSE.
    Operates completely locally without requiring paid third-party providers.
    """

    def send(self, recipient: str, subject: str, content: str) -> bool:
        """
        Send a Web Broadcast.
        For a local system, we record this broadcast to the server log.
        In a fully scaled application, this would push a message to Redis Pub/Sub,
        which Socket.io or FastAPI WebSockets would then emit to the client.
        """
        try:
            # Here we just log the action to fulfill the local broadcast requirement
            logger.info(f"WEB BROADCAST TRIGGERED | To: {recipient} | Subject: {subject} | Content: {content}")
            return True
        except Exception as e:
            logger.error(f"Failed to broadcast web message: {str(e)}")
            raise Exception(f"Web broadcast error: {str(e)}")

web_service = WebChannelService()
