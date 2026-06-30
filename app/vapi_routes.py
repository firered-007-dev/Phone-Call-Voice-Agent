import logging
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import CallLog
from app.tools import lookup_order, book_appointment, search_faq
from app.schemas import VapiWebhookPayload

router = APIRouter(prefix="/vapi", tags=["Vapi Integration Webhooks"])
logger = logging.getLogger("uvicorn.error")

@router.post("/webhook")
async def handle_vapi_webhook(payload: VapiWebhookPayload, db: AsyncSession = Depends(get_db)):
    """
    Standardizes webhook notifications from Vapi, dispatching 
    function execution calls directly against the local database context.
    """
    message = payload.message
    message_type = message.get("type")
    
    if message_type == "function-call":
        function_call = message.get("functionCall")
        tool_name = function_call.get("name")
        call_id = message.get("call", {}).get("id", "vapi_session")
        arguments = function_call.get("parameters", {})
        customer_phone = message.get("call", {}).get("customer", {}).get("number", "Unknown")

        logger.info(f"Vapi triggered tool hook: {tool_name}")
        
        if tool_name == "lookup_order":
            res = await lookup_order(db, order_number=arguments.get("order_number"), phone_number=arguments.get("phone_number", customer_phone))
        elif tool_name == "book_appointment":
            res = await book_appointment(db, phone_number=arguments.get("phone_number", customer_phone), date_time=arguments.get("date_time"), service_type=arguments.get("service_type"))
        elif tool_name == "search_faq":
            res = await search_faq(db, query=arguments.get("query"))
        else:
            return {"result": "Requested functionality variant not supported."}
            
        return {"result": res}
        
    elif message_type == "end-of-call-report":
        call_id = message.get("call", {}).get("id")
        transcript = message.get("analysis", {}).get("transcript", "")
        summary = message.get("analysis", {}).get("summary", "")
        customer_phone = message.get("call", {}).get("customer", {}).get("number", "Unknown")
        
        new_log = CallLog(call_sid=call_id, from_number=customer_phone, provider="vapi", transcript=transcript, summary=summary)
        db.add(new_log)
        logger.info(f"Saved independent Vapi summary logging record for reference: {call_id}")
        return {"status": "saved"}

    return {"status": "ignored"}