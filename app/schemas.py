from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ToolExecutionResult(BaseModel):
    success: bool
    data: Optional[str] = None
    error: Optional[str] = None

class VapiWebhookPayload(BaseModel):
    message: dict