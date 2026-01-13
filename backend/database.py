"""
MongoDB Database Configuration
==============================
This file sets up the connection to MongoDB Atlas.

For beginners:
- MongoDB is a NoSQL database that stores data as documents (like JSON)
- We use pymongo to connect Python to MongoDB
- Motor is an async driver, but we'll use pymongo for simplicity
"""

from pymongo import MongoClient
from pymongo.server_api import ServerApi
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MongoDB Connection String
MONGODB_URL = os.getenv(
    "MONGODB_URL",
    "mongodb+srv://jeevan1128:jeevanarul1128@mind-profit.kw3xnzj.mongodb.net/"
)

# Database name
DATABASE_NAME = "taxi_business"

# Create MongoDB client
client = MongoClient(MONGODB_URL, server_api=ServerApi('1'))

# Get the database
db = client[DATABASE_NAME]

# Get the trips collection (like a table in SQL)
trips_collection = db["trips"]


def get_db():
    """
    Returns the database instance.
    In MongoDB, we don't need sessions like in SQL databases.
    """
    return db


def test_connection():
    """
    Test if MongoDB connection is working.
    """
    try:
        client.admin.command('ping')
        print("✅ Successfully connected to MongoDB!")
        return True
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        return False


if __name__ == "__main__":
    test_connection()
