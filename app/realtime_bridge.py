import asyncio
import json
import base64
import logging
from fastapi import WebSocket
import websockets
from app.config import settings
from app.database import AsyncSessionLocal
from app.tool_definitions import RECEPTIONIST_TOOLS
from app.tools import lookup_order, book_appointment, search_faq
from app.twilio_actions import execute_human_transfer
from app.call_summary import generate_and_save_summary

logger = logging.getLogger("uvicorn.error")

class RealtimeBridge:
    def __init__(self, twilio_ws: WebSocket, call_sid: str, from_number: str):
        self.twilio_ws = twilio_ws
        self.call_sid = call_sid
        self.from_number = from_number
        self.openai_ws = None
        self.stream_sid = None
        self.transcript_accumulator = []
        self.transferred = False

    async def connect_to_openai(self):
        headers = {
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}"
        }
        url = f"wss://api.openai.com/v1/realtime?model={settings.OPENAI_REALTIME_MODEL}"
        self.openai_ws = await websockets.connect(url, extra_headers=headers)
        await self._initialize_session()

    async def _initialize_session(self):
        session_update = {
            "type": "session.update",
            "session": {
                "type": "realtime",
                "output_modalities": ["audio"],
                "instructions": (
                    "You are the professional, helpful AI receptionist for OmniCorp. "
                    "Handle customer questions, schedule appointments, and retrieve orders using tools. "
                    "Keep responses concise and pleasant—remember this is a real-time phone call. "
                    "If the user wants a human or if you cannot help, run 'transfer_to_human'. "
                    f"The customer's verified inbound phone number is: {self.from_number}."
                ),
                "audio": {
                    "input": {"format": {"type": "audio/pcmu"}},
                    "output": {"format": {"type": "audio/pcmu"}, "voice": settings.OPENAI_VOICE}
                },
                "tools": RECEPTIONIST_TOOLS,
                "tool_choice": "auto"
            }
        }
        await self.openai_ws.send(json.dumps(session_update))
        logger.item("Initialized OpenAI GA Realtime session configurations.")

    async def run(self):
        try:
            await asyncio.gather(
                self._handle_twilio_stream(),
                self._handle_openai_stream()
            )
        except Exception as e:
            logger.error(f"Exception inside runtime loop processing bridge: {str(e)}")
        finally:
            await self.close()

    async def _handle_twilio_stream(self):
        async for message in self.twilio_ws.iter_text():
            try:
                data = json.loads(message)
                event_type = data.get("event")
                
                if event_type == "start":
                    self.stream_sid = data["start"]["streamSid"]
                    logger.info(f"Twilio Streaming established: Stream ID {self.stream_sid}")
                elif event_type == "media":
                    # Directly route base64 audio/pcmu payload to OpenAI
                    audio_payload = data["media"]["payload"]
                    audio_append = {
                        "type": "input_audio_buffer.append",
                        "audio": audio_payload
                    }
                    if self.openai_ws and self.openai_ws.open:
                        await self.openai_ws.send(json.dumps(audio_append))
                elif event_type == "stop":
                    logger.info("Received termination event directly via carrier stream.")
                    break
            except Exception as e:
                logger.error(f"Error routing data frame inbound from Twilio: {str(e)}")

    async def _handle_openai_stream(self):
        async for message_str in self.openai_ws:
            try:
                event = json.loads(message_str)
                event_type = event.get("type")

                # Robust check matching GA output naming conventions
                if event_type == "response.output_audio.delta":
                    media_payload = {
                        "event": "media",
                        "streamSid": self.stream_sid,
                        "media": {"payload": event["delta"]}
                    }
                    await self.twilio_ws.send_json(media_payload)
                
                elif event_type == "response.output_audio_transcript.done":
                    text = event.get("transcript", "")
                    self.transcript_accumulator.append(f"AI: {text}")
                
                elif event_type == "conversation.item.input_audio_transcription.done":
                    text = event.get("transcript", "")
                    self.transcript_accumulator.append(f"Customer: {text}")

                elif event_type == "response.function_call_arguments.done":
                    await self._dispatch_tool(event)

            except Exception as e:
                logger.error(f"Error routing data frame outbound from OpenAI: {str(e)}")

    async def _dispatch_tool(self, event: dict):
        tool_name = event.get("name")
        call_id = event.get("call_id")
        arguments = json.loads(event.get("arguments", "{}"))
        
        logger.info(f"Executing tool request: {tool_name} with params {arguments}")
        
        async with AsyncSessionLocal() as db:
            if tool_name == "lookup_order":
                res = await lookup_order(db, order_number=arguments.get("order_number"), phone_number=arguments.get("phone_number", self.from_number))
            elif tool_name == "book_appointment":
                res = await book_appointment(db, phone_number=arguments.get("phone_number", self.from_number), date_time=arguments.get("date_time"), service_type=arguments.get("service_type"))
            elif tool_name == "search_faq":
                res = await search_faq(db, query=arguments.get("query"))
            elif tool_name == "transfer_to_human":
                self.transferred = True
                execute_human_transfer(self.call_sid)
                res = "Initiating telephone carrier transfer to human desk now."
            else:
                res = "Target requested tool execution method mapping not supported."

        # Send tool execution result back to OpenAI
        output_event = {
            "type": "conversation.item.create",
            "item": {
                "type": "function_call_output",
                "call_id": call_id,
                "output": res
            }
        }
        await self.openai_ws.send(json.dumps(output_event))
        
        # Request system response based on tool output
        await self.openai_ws.send(json.dumps({"type": "response.create"}))
        self.transcript_accumulator.append(f"System [Executed {tool_name}]: {res}")

    async def close(self):
        if self.openai_ws and self.openai_ws.open:
            await self.openai_ws.close()
        
        # Fire-and-forget summary creation
        full_transcript = "\n".join(self.transcript_accumulator)
        asyncio.create_task(generate_and_save_summary(self.call_sid, full_transcript))