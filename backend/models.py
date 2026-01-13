"""
Database Models
===============
This file defines how our data is structured in the database.

For beginners:
- A "model" is like a blueprint for a table in the database
- Each class represents one table
- Each attribute (like customer_name) represents a column
"""

from sqlalchemy import Column, Integer, String, Numeric, DateTime
from sqlalchemy.sql import func
from database import Base


class Trip(Base):
    """
    Trip Model - Represents a taxi trip in the database
    
    Each trip records:
    - Who the customer was
    - Where they went (pickup to drop location)
    - How far they traveled
    - How much they paid
    - How much profit we made
    """
    
    # This is the actual table name in PostgreSQL
    __tablename__ = "trips"
    
    # Primary Key - Unique identifier for each trip
    # SERIAL means it auto-increments (1, 2, 3, 4...)
    id = Column(Integer, primary_key=True, index=True)
    
    # Customer Information
    customer_name = Column(String(100), nullable=False)
    
    # Location Details
    pickup_location = Column(String(200), nullable=False)
    drop_location = Column(String(200), nullable=False)
    
    # Distance and Pricing
    # Numeric(10,2) means up to 10 digits, with 2 decimal places
    # Example: 12345678.99
    distance_km = Column(Numeric(10, 2), nullable=False)
    cost_per_km = Column(Numeric(10, 2), nullable=False)
    fuel_cost = Column(Numeric(10, 2), nullable=False)
    
    # Calculated Fields
    # total_cost = distance_km × cost_per_km
    total_cost = Column(Numeric(10, 2), nullable=False)
    
    # profit = total_cost - fuel_cost
    profit = Column(Numeric(10, 2), nullable=False)
    
    # Timestamp - Automatically set when a trip is created
    created_at = Column(DateTime(timezone=True), server_default=func.now())
