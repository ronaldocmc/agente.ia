import asyncio
import threading
import unittest
from http.server import HTTPServer
from unittest.mock import Mock
from backend import handler, DemoProvider
from mcp_client import consultar_mcp

class MCPIntegrationTest(unittest.IsolatedAsyncioTestCase):
    async def check_backend(self, provider, expected):
        server = HTTPServer(("127.0.0.1", 8765), handler(provider))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = await asyncio.wait_for(consultar_mcp(), timeout=30)
            self.assertEqual(result, {"status": expected})
        finally:
            await asyncio.to_thread(server.shutdown)
            server.server_close()
            thread.join()

    async def test_authorized(self):
        await self.check_backend(DemoProvider(), "AUTHORIZED")

    async def test_denied(self):
        await self.check_backend(Mock(read=Mock(return_value="fake-wrong")), "DENIED")

    async def test_backend_offline(self):
        # A porta deve estar livre; não utilize um servidor de terceiros.
        with HTTPServer(("127.0.0.1", 8765), handler(DemoProvider())) as reserved:
            # O socket está vinculado, mas não atende requisições.
            reserved.socket.close()
            result = await asyncio.wait_for(consultar_mcp(), timeout=30)
            self.assertEqual(result, {"status": "UNAVAILABLE"})

    async def test_unavailable(self):
        await self.check_backend(Mock(read=Mock(side_effect=OSError("synthetic-sensitive-error"))), "UNAVAILABLE")

if __name__ == "__main__":
    unittest.main()
