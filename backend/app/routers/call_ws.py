from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.chat import Chat
from app.dependencies import authenticate_websocket

router = APIRouter(prefix="/user/{user_id}/chats/{chat_id}/calls", tags=["Calls"])

active_connections: dict[int, WebSocket] = {}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.websocket("/ws")
async def call_ws(
    websocket: WebSocket,
    user_id: int,
    chat_id: int,
    token: str = Query(...),
    db: Session = Depends(get_db),
):
    try:
        principal = authenticate_websocket(token, db)
    except HTTPException:
        await websocket.close(code=1008)
        return
    if principal.id is None or principal.id != user_id:
        await websocket.close(code=1008)
        return

    # validate chat exists and user is participant
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        await websocket.close(code=4000)
        return
    if user_id not in [chat.user1_id, chat.user2_id]:
        await websocket.close(code=1008)
        return

    await websocket.accept()
    active_connections[user_id] = websocket

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")
            target_id = data.get("to")
            payload = data.get("payload")

            if target_id in [chat.user1_id, chat.user2_id] and target_id in active_connections:
                await active_connections[target_id].send_json({
                    "from": user_id,
                    "chat_id": chat_id,
                    "type": msg_type,
                    "payload": payload
                })
            else:
                await websocket.send_json({"error": f"User {target_id} not connected"})
    except WebSocketDisconnect:
        del active_connections[user_id]
