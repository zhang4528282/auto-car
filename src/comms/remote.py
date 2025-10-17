"""Remote control server stub (WebSocket-based)"""
import asyncio
import json
import websockets


class RemoteServer:
    def __init__(self, host: str = "0.0.0.0", port: int = 8765):
        self.host = host
        self.port = port

    async def handler(self, websocket, path):
        async for message in websocket:
            try:
                data = json.loads(message)
                print("Received remote command:", data)
            except Exception:
                print("Malformed message")

    def run(self):
        loop = asyncio.get_event_loop()
        server = websockets.serve(self.handler, self.host, self.port)
        loop.run_until_complete(server)
        print(f"Remote server listening on ws://{self.host}:{self.port}")
        loop.run_forever()
