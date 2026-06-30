import datetime
from sqlalchemy import String, Integer, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Customer(Base):
    __tablename__ = "customers"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    phone_number: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=True)
    last_name: Mapped[str] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

    orders = relationship("Order", back_populates="customer", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="customer", cascade="all, delete-orphan")

class Order(Base):
    __tablename__ = "orders"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(Integer, ForeignKey("customers.id"), index=True)
    order_number: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(30))  # e.g., 'Processing', 'Shipped', 'Delivered'
    items_summary: Mapped[str] = mapped_column(Text)
    estimated_delivery: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=True)
    
    customer = relationship("Customer", back_populates="orders")

class Appointment(Base):
    __tablename__ = "appointments"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(Integer, ForeignKey("customers.id"), index=True)
    appointment_time: Mapped[datetime.datetime] = mapped_column(DateTime, index=True)
    service_type: Mapped[str] = mapped_column(String(100))  # e.g., 'Consultation', 'Tech Repair'
    status: Mapped[str] = mapped_column(String(30), default="Booked") # 'Booked', 'Cancelled'
    
    customer = relationship("Customer", back_populates="appointments")

class FAQ(Base):
    __tablename__ = "faqs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    keywords: Mapped[str] = mapped_column(String(255), index=True) # comma-separated search terms
    question: Mapped[str] = mapped_column(String(255))
    answer: Mapped[str] = mapped_column(Text)

class CallLog(Base):
    __tablename__ = "call_logs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    call_sid: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    from_number: Mapped[str] = mapped_column(String(20))
    provider: Mapped[str] = mapped_column(String(20))  # 'twilio' or 'vapi'
    transcript: Mapped[str] = mapped_column(Text, nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=True)
    transferred_to_human: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)