from fastapi import FastAPI, WebSocket
from typing import List

app = FastAPI()

clients: List[WebSocket] = []


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.append(websocket)

    try:
        while True:
            data = await websocket.receive_text()

            for client in clients:
                await client.send_text(data)

    except:
        clients.remove(websocket)