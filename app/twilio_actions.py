import logging
from twilio.rest import Client
from app.config import settings

logger = logging.getLogger("uvicorn.error")

def execute_human_transfer(call_sid: str):
    """
    Uses Twilio REST API to dynamically modify the instruction profile 
    of an ongoing call, redirecting it to a human phone number.
    """
    try:
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        twiml_payload = f"<Response><Say>Please hold while I route you directly to an expert team member.</Say><Dial>{settings.HUMAN_TRANSFER_NUMBER}</Dial></Response>"
        
        client.calls(call_sid).update(twiml=twiml_payload)
        logger.info(f"Successfully transferred call_sid {call_sid} to human agent target.")
    except Exception as e:
        logger.error(f"Failed critical REST transfer execution for call_sid {call_sid}: {str(e)}")