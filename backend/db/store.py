"""
Database store with MongoDB fallback to in-memory storage.
Attempts MongoDB connection first, falls back to in-memory if it fails.
"""

import os
from typing import Any, Dict, List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try MongoDB first, fallback to in-memory
USE_MONGODB = False
client = None
db = None

try:
    from pymongo import MongoClient
    MONGO_URI = os.getenv("MONGO_URI")
    
    if MONGO_URI:
        print("🔄 Attempting MongoDB connection...")
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        db = client["gigarmor_db"]
        
        # Test connection
        db.command("ping")
        USE_MONGODB = True
        print("✅ MongoDB connected successfully!")
    else:
        print("⚠️  No MONGO_URI found in environment")
        
except Exception as e:
    print(f"❌ MongoDB connection failed: {str(e)[:100]}...")
    print("🔄 Falling back to in-memory storage")
    USE_MONGODB = False
    client = None
    db = None

# ─── MongoDB Dictionary Wrapper ─────────────────────────────────────────────

class MongoDict:
    """Dictionary-like proxy for MongoDB collections."""
    def __init__(self, collection_name: str):
        self._col = db[collection_name]
        
    def values(self) -> List[dict]:
        return list(self._col.find({}, {"_id": 0}))
        
    def __getitem__(self, key: int) -> dict:
        doc = self._col.find_one({"id": key}, {"_id": 0})
        if not doc:
            raise KeyError(key)
        return doc
        
    def get(self, key: int, default=None) -> Any:
        doc = self._col.find_one({"id": key}, {"_id": 0})
        return doc if doc else default

    def __setitem__(self, key: int, value: dict):
        value["id"] = key
        update_doc = {k: v for k, v in value.items() if k != "_id"}
        self._col.update_one({"id": key}, {"$set": update_doc}, upsert=True)

# ─── Storage Tables ─────────────────────────────────────────────────────────

if USE_MONGODB:
    # MongoDB storage
    users = MongoDict("users")
    workers = MongoDict("workers")
    policies = MongoDict("policies")
    claims = MongoDict("claims")
    triggers = MongoDict("triggers")
    fraud_flags = MongoDict("fraud_flags")
    print("📊 Using MongoDB for data persistence")
else:
    # In-memory storage
    users: Dict[int, dict] = {}
    workers: Dict[int, dict] = {}
    policies: Dict[int, dict] = {}
    claims: Dict[int, dict] = {}
    triggers: Dict[int, dict] = {}
    fraud_flags: Dict[int, dict] = {}
    print("💾 Using in-memory storage (data will not persist)")

# ─── Auto-increment counters ─────────────────────────────────────────────────

_counters: Dict[str, int] = {}

def next_id(table: str) -> int:
    """Generate sequential IDs."""
    if USE_MONGODB and db:
        try:
            doc = db.counters.find_one_and_update(
                {"_id": table},
                {"$inc": {"seq": 1}},
                upsert=True,
                return_document=True
            )
            return doc.get("seq", 1)
        except Exception:
            # Fallback to in-memory counter
            pass
    
    # In-memory counter
    if table not in _counters:
        _counters[table] = 0
    _counters[table] += 1
    return _counters[table]

def get_table(table: str):
    """Get a table by name."""
    tables = {
        "users": users,
        "workers": workers,
        "policies": policies,
        "claims": claims,
        "triggers": triggers,
        "fraud_flags": fraud_flags,
    }
    return tables.get(table, {})
