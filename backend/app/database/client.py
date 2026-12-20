"""MongoDB client factory (PyMongo async API). The client connects lazily, on first use."""
from pymongo import AsyncMongoClient

from app.config.settings import get_settings


def create_client() -> AsyncMongoClient:
    settings = get_settings()
    return AsyncMongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000)
