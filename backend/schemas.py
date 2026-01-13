"""
Pydantic Schemas
================
This file defines the shape of data going in and out of our API.

For beginners:
- Schemas are like forms that validate data
- They ensure the data has the right fields and types
- "Base" schemas are for creating, "Response" schemas are for returning
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from decimal import Decimal


class TripBase(BaseModel):
    """
    Base schema with common trip fields.
    Used as a parent for other schemas.
    """
    customer_name: str = Field(..., min_length=1, max_length=100, 
                                description="Name of the customer")
    pickup_location: str = Field(..., min_length=1, max_length=200,
                                  description="Where the customer was picked up")
    drop_location: str = Field(..., min_length=1, max_length=200,
                                description="Where the customer was dropped off")
    distance_km: Decimal = Field(..., gt=0, 
                                  description="Distance traveled in kilometers")
    cost_per_km: Decimal = Field(..., gt=0,
                                  description="Rate charged per kilometer")
    fuel_cost: Decimal = Field(..., ge=0,
                                description="Fuel expense for this trip")


class TripCreate(TripBase):
    """
    Schema for creating a new trip.
    Inherits all fields from TripBase.
    
    Note: total_cost and profit are calculated automatically,
    so we don't need them here.
    """
    pass


class TripUpdate(BaseModel):
    """
    Schema for updating an existing trip.
    All fields are optional - only update what's provided.
    """
    customer_name: Optional[str] = Field(None, min_length=1, max_length=100)
    pickup_location: Optional[str] = Field(None, min_length=1, max_length=200)
    drop_location: Optional[str] = Field(None, min_length=1, max_length=200)
    distance_km: Optional[Decimal] = Field(None, gt=0)
    cost_per_km: Optional[Decimal] = Field(None, gt=0)
    fuel_cost: Optional[Decimal] = Field(None, ge=0)


class TripResponse(TripBase):
    """
    Schema for returning trip data to the client.
    Includes all fields plus calculated ones.
    """
    id: int
    total_cost: Decimal
    profit: Decimal
    created_at: datetime
    
    class Config:
        # Allows the schema to work with SQLAlchemy models
        from_attributes = True


class StatsResponse(BaseModel):
    """
    Schema for returning overall statistics.
    """
    total_trips: int = Field(..., description="Total number of trips")
    total_revenue: Decimal = Field(..., description="Sum of all trip costs")
    total_fuel_cost: Decimal = Field(..., description="Sum of all fuel costs")
    total_profit: Decimal = Field(..., description="Total profit earned")
    total_distance: Decimal = Field(..., description="Total distance covered")
