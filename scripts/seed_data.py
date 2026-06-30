import asyncio
import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import AsyncSessionLocal
from app.models import FAQ, Customer, Order

async def seed():
    print("Seeding database mock entities...")
    async with AsyncSessionLocal() as db:
        # Populate FAQs
        faqs = [
            FAQ(keywords="hours, open, operational, time", question="What are your hours of operation?", answer="We are open Monday through Friday, from 8:00 AM to 6:00 PM EST. We are closed on major national holidays."),
            FAQ(keywords="location, address, office, physical", question="Where are you located?", answer="Our main headquarters is at 100 Innovation Way, Suite 400, Tech City, NY 10001."),
            FAQ(keywords="refund, return, change, policy", question="What is your return policy?", answer="We offer a 30-day money-back guarantee on all products. Items must be in their original packaging and unused.")
        ]
        db.add_all(faqs)
        
        # Populate Customer & Order Data
        customer = Customer(phone_number="+15551234567", first_name="John", last_name="Doe")
        db.add(customer)
        await db.flush()
        
        order = Order(
            customer_id=customer.id,
            order_number="ORD1001",
            status="Shipped",
            items_summary="1x Premium AI Hardware Accelerator Board, 2x High-Speed Connecting Links",
            estimated_delivery=datetime.datetime.utcnow() + datetime.timedelta(days=2)
        )
        db.add(order)
        await db.commit()
    print("Database seeding completed successfully.")

if __name__ == "__main__":
    asyncio.run(seed())