import time
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from app.services.live_stream_manager import live_stream_manager

router = APIRouter(prefix="/monitoring", tags=["Live Monitoring"])

@router.post("/live/{session_id}/frame")
async def post_live_frame(session_id: int, file: UploadFile = File(...)):
    contents = await file.read()
    result = live_stream_manager.process_client_frame(session_id, contents)
    return result

def iter_video_stream(session_id: int):
    while True:
        frame_bytes = live_stream_manager.get_latest_frame(session_id)
        if frame_bytes:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        else:
            time.sleep(0.04)

@router.get("/live/{session_id}/video-feed")
def get_live_video_feed(session_id: int):
    return StreamingResponse(
        iter_video_stream(session_id),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

@router.get("/live/{session_id}/state")
def get_live_session_state(session_id: int):
    session_data = live_stream_manager.active_sessions.get(session_id)
    if not session_data:
        return {"session_id": session_id, "is_running": False, "tracked_students": []}
        
    return {
        "session_id": session_id,
        "is_running": session_data.get("is_running", False),
        "is_paused": session_data.get("is_paused", False),
        "data": session_data.get("latest_data", {})
    }

