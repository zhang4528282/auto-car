"""Simulate remote control commands for testing the websocket server."""
import asyncio
import websockets
import json


async def run():
    uri = 'ws://localhost:8765/ws'
    async with websockets.connect(uri) as ws:
        await ws.send(json.dumps({'action': 'move', 'dir': 'forward', 'speed': 0.6}))
        await asyncio.sleep(1)
        await ws.send(json.dumps({'action': 'stop'}))


if __name__ == '__main__':
    asyncio.run(run())
