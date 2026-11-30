import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.live_stream_manager import live_stream_manager

router = APIRouter(prefix="/ws", tags=["WebSockets"])

@router.websocket("/monitoring/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: int):
    await websocket.accept()
    try:
        while True:
            session_data = live_stream_manager.active_sessions.get(session_id)
            if session_data and session_data.get("latest_data"):
                data = session_data["latest_data"]
                await websocket.send_json(data)
            else:
                await websocket.send_json({"session_id": session_id, "is_waiting": True})
            await asyncio.sleep(0.1) # 10 updates per second
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"WebSocket error: {e}")

