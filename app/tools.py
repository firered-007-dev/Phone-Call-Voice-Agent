import datetime
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Customer, Order, Appointment, FAQ

async def lookup_order(db: AsyncSession, order_number: str = None, phone_number: str = None) -> str:
    if not order_number and not phone_number:
        return "Error: You must provide either an order number or a phone number to track an order."
    
    if order_number:
        stmt = select(Order).where(Order.order_number == order_number.strip().upper())
    else:
        stmt = select(Order).join(Customer).where(Customer.phone_number == phone_number.strip())
        
    result = await db.execute(stmt)
    order = result.scalars().first()
    
    if not order:
        return f"No active order found matching the criteria: {order_number or phone_number}."
    
    return (f"Order Found: Number: {order.order_number} | Status: {order.status} | "
            f"Details: {order.items_summary} | Delivery Target: {order.estimated_delivery}")

async def book_appointment(db: AsyncSession, phone_number: str, date_time: str, service_type: str) -> str:
    try:
        dt = datetime.datetime.fromisoformat(date_time.replace("Z", ""))
    except ValueError:
        return "Error: The provided date or time format is invalid. Please supply ISO-8601 strings."

    stmt = select(Customer).where(Customer.phone_number == phone_number.strip())
    result = await db.execute(stmt)
    customer = result.scalars().first()
    
    if not customer:
        customer = Customer(phone_number=phone_number.strip(), first_name="Valued", last_name="Customer")
        db.add(customer)
        await db.flush()
        
    appointment = Appointment(customer_id=customer.id, appointment_time=dt, service_type=service_type, status="Booked")
    db.add(appointment)
    await db.flush()
    
    return f"Success: Appointment confirmed for {service_type} on {dt.strftime('%B %d, %Y at %I:%M %p')}."

async def search_faq(db: AsyncSession, query: str) -> str:
    stmt = select(FAQ)
    result = await db.execute(stmt)
    faqs = result.scalars().all()
    
    words = query.lower().split()
    best_match = None
    max_hits = 0
    
    for faq in faqs:
        hits = sum(1 for w in words if w in faq.keywords.lower() or w in faq.question.lower())
        if hits > max_hits:
            max_hits = hits
            best_match = faq
            
    if best_match and max_hits > 0:
        return f"Context Found for '{best_match.question}': {best_match.answer}"
        
    return "No exact internal match found. Use your general business judgment to politely answer or offer human transfer."