"""
FastAPI Main Application with MongoDB
=====================================
This is the entry point of our taxi business API.

For beginners:
- FastAPI is a modern Python web framework
- MongoDB stores data as documents (like JSON objects)
- Each trip is a document in the "trips" collection

To run this application:
    cd backend
    uvicorn main:app --reload

Then visit http://localhost:8000/docs to see the API documentation!
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from bson import ObjectId
from bson.errors import InvalidId
from datetime import datetime
from typing import List
from decimal import Decimal
import os

# Import our database
from database import trips_collection, test_connection

# Import schemas
from schemas import TripCreate, TripUpdate, TripResponse, StatsResponse

# Test database connection on startup
print("Testing MongoDB connection...")
test_connection()

# Create the FastAPI application
app = FastAPI(
    title="Taxi Business API",
    description="A simple API to manage taxi trips and calculate profits (MongoDB)",
    version="1.0.0"
)

# Enable CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================
# HELPER FUNCTIONS
# ============================================

def calculate_trip_costs(distance_km: float, cost_per_km: float, fuel_cost: float):
    """
    Calculate the total cost and profit for a trip.
    """
    total_cost = distance_km * cost_per_km
    profit = total_cost - fuel_cost
    return round(total_cost, 2), round(profit, 2)


def trip_helper(trip) -> dict:
    """
    Convert MongoDB document to response format.
    MongoDB uses _id as the unique identifier.
    """
    return {
        "id": str(trip["_id"]),
        "customer_name": trip["customer_name"],
        "pickup_location": trip["pickup_location"],
        "drop_location": trip["drop_location"],
        "distance_km": trip["distance_km"],
        "cost_per_km": trip["cost_per_km"],
        "fuel_cost": trip["fuel_cost"],
        "total_cost": trip["total_cost"],
        "profit": trip["profit"],
        "created_at": trip["created_at"]
    }



# ============================================
# API ENDPOINTS
# ============================================



@app.get("/api/trips")
def get_all_trips():
    """Get all trips from the database."""
    trips = []
    for trip in trips_collection.find().sort("created_at", -1):
        trips.append(trip_helper(trip))
    return trips


@app.get("/api/trips/{trip_id}")
def get_trip(trip_id: str):
    """Get a specific trip by its ID."""
    try:
        trip = trips_collection.find_one({"_id": ObjectId(trip_id)})
        if not trip:
            raise HTTPException(status_code=404, detail="Trip not found")
        return trip_helper(trip)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid trip ID format")


@app.post("/api/trips")
def create_trip(trip_data: TripCreate):
    """Create a new trip."""
    # Calculate costs
    total_cost, profit = calculate_trip_costs(
        float(trip_data.distance_km),
        float(trip_data.cost_per_km),
        float(trip_data.fuel_cost)
    )
    
    # Create trip document
    trip_doc = {
        "customer_name": trip_data.customer_name,
        "pickup_location": trip_data.pickup_location,
        "drop_location": trip_data.drop_location,
        "distance_km": float(trip_data.distance_km),
        "cost_per_km": float(trip_data.cost_per_km),
        "fuel_cost": float(trip_data.fuel_cost),
        "total_cost": total_cost,
        "profit": profit,
        "created_at": datetime.utcnow()
    }
    
    # Insert into MongoDB
    result = trips_collection.insert_one(trip_doc)
    
    # Fetch and return the created trip
    new_trip = trips_collection.find_one({"_id": result.inserted_id})
    return trip_helper(new_trip)


@app.put("/api/trips/{trip_id}")
def update_trip(trip_id: str, trip_data: TripUpdate):
    """Update an existing trip."""
    try:
        # Check if trip exists
        existing_trip = trips_collection.find_one({"_id": ObjectId(trip_id)})
        if not existing_trip:
            raise HTTPException(status_code=404, detail="Trip not found")
        
        # Build update document
        update_data = trip_data.model_dump(exclude_unset=True)
        
        # Convert Decimal to float for MongoDB
        for key in ['distance_km', 'cost_per_km', 'fuel_cost']:
            if key in update_data and update_data[key] is not None:
                update_data[key] = float(update_data[key])
        
        # Merge with existing data for cost calculation
        merged = {**existing_trip, **update_data}
        
        # Recalculate costs
        total_cost, profit = calculate_trip_costs(
            merged["distance_km"],
            merged["cost_per_km"],
            merged["fuel_cost"]
        )
        update_data["total_cost"] = total_cost
        update_data["profit"] = profit
        
        # Update in MongoDB
        trips_collection.update_one(
            {"_id": ObjectId(trip_id)},
            {"$set": update_data}
        )
        
        # Return updated trip
        updated_trip = trips_collection.find_one({"_id": ObjectId(trip_id)})
        return trip_helper(updated_trip)
        
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid trip ID format")


@app.delete("/api/trips/{trip_id}")
def delete_trip(trip_id: str):
    """Delete a trip from the database."""
    try:
        result = trips_collection.delete_one({"_id": ObjectId(trip_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Trip not found")
        return {"message": f"Trip {trip_id} deleted successfully"}
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid trip ID format")


@app.get("/api/stats")
def get_stats():
    """Get overall business statistics."""
    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_trips": {"$sum": 1},
                "total_revenue": {"$sum": "$total_cost"},
                "total_fuel_cost": {"$sum": "$fuel_cost"},
                "total_profit": {"$sum": "$profit"},
                "total_distance": {"$sum": "$distance_km"}
            }
        }
    ]
    
    result = list(trips_collection.aggregate(pipeline))
    
    if not result:
        return {
            "total_trips": 0,
            "total_revenue": 0,
            "total_fuel_cost": 0,
            "total_profit": 0,
            "total_distance": 0
        }
    
    stats = result[0]
    return {
        "total_trips": stats["total_trips"],
        "total_revenue": round(stats["total_revenue"], 2),
        "total_fuel_cost": round(stats["total_fuel_cost"], 2),
        "total_profit": round(stats["total_profit"], 2),
        "total_distance": round(stats["total_distance"], 2)
    }


# Mount the frontend directory at the root
# html=True means it will serve index.html automatically
# This must be placed AFTER all other API routes
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")


# ============================================
# RUN THE SERVER
# ============================================

if __name__ == "__main__":
    import uvicorn
    print("Starting Taxi Business API...")
    print("Visit http://localhost:8000/docs for API documentation")
    uvicorn.run(app, host="0.0.0.0", port=8000)
