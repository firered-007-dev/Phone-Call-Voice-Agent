import logging
from fastapi import APIRouter, Request, Depends, WebSocket
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import CallLog
from app.config import settings
from app.realtime_bridge import RealtimeBridge

router = APIRouter(prefix="/twilio", tags=["Twilio Telephone Portal"])
logger = logging.getLogger("uvicorn.error")

@router.post("/incoming-call")
async def handle_incoming_call(request: Request, db: AsyncSession = Depends(get_db)):
    """
    TwiML configuration mapping that accepts standard inbound voice channels 
    and hooks up bidirectional streaming elements.
    """
    form_data = await request.form()
    call_sid = form_data.get("CallSid")
    from_number = form_data.get("From", "Unknown Caller")
    
    # Track the inbound call log
    new_log = CallLog(call_sid=call_sid, from_number=from_number, provider="twilio")
    db.add(new_log)
    
    # Strip protocol header for dynamic websocket URL generation
    websocket_base = settings.PUBLIC_BASE_URL.replace("https://", "").replace("http://", "")
    stream_url = f"wss://{websocket_base}/twilio/media-stream/{call_sid}/{from_number}"
    
    twiml_payload = f"""<?xml version="1.0" encoding="UTF-8"?>
    <Response>
        <Say voice="Polly.Joanna">Thank you for calling. Connecting you to the automated reception deck now.</Say>
        <Connect>
            <Stream url="{stream_url}" />
        </Connect>
    </Response>"""
    
    return Response(content=twiml_payload, media_type="application/xml")

@router.websocket("/media-stream/{call_sid}/{from_number}")
async def media_stream_endpoint(websocket: WebSocket, call_sid: str, from_number: str):
    await websocket.accept()
    logger.info(f"Accepted inbound voice stream websocket channel for Call SID: {call_sid}")
    
    bridge = RealtimeBridge(twilio_ws=websocket, call_sid=call_sid, from_number=from_number)
    await bridge.connect_to_openai()
    await bridge.run()

@router.post("/call-status")
async def handle_call_status(request: Request):
    form_data = await request.form()
    logger.info(f"Twilio Call Status Webhook received for SID: {form_data.get('CallSid')} Status: {form_data.get('CallStatus')}")
    return {"status": "processed"}