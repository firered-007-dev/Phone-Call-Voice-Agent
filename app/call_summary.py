import logging
from openai import AsyncOpenAI
from sqlalchemy import select, update
from app.database import AsyncSessionLocal
from app.models import CallLog
from app.config import settings

logger = logging.getLogger("uvicorn.error")

async def generate_and_save_summary(call_sid: str, final_transcript: str):
    if not final_transcript.strip():
        logger.info(f"Transcript empty for {call_sid}. Skipping summary summary generation.")
        return

    try:
        openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        response = await openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional call analytical tool. Distill caller queries, tool outcomes, and outstanding tasks into concise, high-impact business logs under 4 bullet points."},
                {"role": "user", "content": f"Analyze the following reception phone transcript:\n\n{final_transcript}"}
            ]
        )
        summary_text = response.choices[0].message.content
        
        async with AsyncSessionLocal() as db:
            stmt = update(CallLog).where(CallLog.call_sid == call_sid).values(
                transcript=final_transcript,
                summary=summary_text
            )
            await db.execute(stmt)
            await db.commit()
            logger.info(f"Successfully committed asynchronous chat log summary for {call_sid}.")
    except Exception as e:
        logger.error(f"Error compiling automated chat completion summary for {call_sid}: {str(e)}")