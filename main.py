from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import JSONResponse
from pymongo import MongoClient
from bson import ObjectId
import os


app = FastAPI(title="FastAPIMongoAPI", description="Dynamic FastAPI REST API with MongoDB Atlas (no models)")


def get_mongo_client() -> MongoClient:
	"""Create and return a MongoDB client using environment variables."""
	mongodb_uri = os.environ.get("MONGODB_URI", "")
	if not mongodb_uri:
		raise RuntimeError("MONGODB_URI environment variable is not set.")
	return MongoClient(mongodb_uri)


def get_database():
	"""Return a MongoDB database handle using DB_NAME env var."""
	db_name = os.environ.get("DB_NAME", "")
	if not db_name:
		raise RuntimeError("DB_NAME environment variable is not set.")
	client = get_mongo_client()
	return client[db_name]


def convert_object_ids(value):
	"""Recursively convert ObjectId instances to strings for JSON serialization."""
	if isinstance(value, ObjectId):
		return str(value)
	if isinstance(value, list):
		return [convert_object_ids(item) for item in value]
	if isinstance(value, dict):
		return {key: convert_object_ids(val) for key, val in value.items()}
	return value


@app.get("/{entity}")
def get_all(entity: str):
	"""Fetch all documents from the specified collection (entity)."""
	db = get_database()
	collection = db[entity]
	documents = list(collection.find())
	for document in documents:
		if "_id" in document:
			document["_id"] = str(document["_id"])  # serialize ObjectId
	return JSONResponse(content=documents)


@app.get("/{entity}/{item_id}")
def get_by_id(entity: str, item_id: str):
	"""Fetch a single document by its MongoDB ObjectId from the specified collection."""
	try:
		object_id = ObjectId(item_id)
	except Exception:
		raise HTTPException(status_code=400, detail="Invalid ObjectId format")

	db = get_database()
	collection = db[entity]
	document = collection.find_one({"_id": object_id})
	if not document:
		raise HTTPException(status_code=404, detail="Document not found")

	document["_id"] = str(document["_id"])  # serialize ObjectId
	return JSONResponse(content=document)


@app.post("/{entity}", status_code=201)
def save_new(entity: str, payload: dict = Body(...)):
	"""Save a new JSON object exactly as received."""
	db = get_database()
	collection = db[entity]
	insert_result = collection.insert_one(payload)
	created = collection.find_one({"_id": insert_result.inserted_id})
	created["_id"] = str(created["_id"])  # serialize ObjectId
	return JSONResponse(content=created)


@app.put("/{entity}/{item_id}")
def update(entity: str, item_id: str, payload: dict = Body(...)):
	"""Update an existing document by its ObjectId with provided JSON fields."""
	try:
		object_id = ObjectId(item_id)
	except Exception:
		raise HTTPException(status_code=400, detail="Invalid ObjectId format")

	db = get_database()
	collection = db[entity]
	update_result = collection.update_one({"_id": object_id}, {"$set": payload})
	if update_result.matched_count == 0:
		raise HTTPException(status_code=404, detail="Document not found")

	updated = collection.find_one({"_id": object_id})
	updated["_id"] = str(updated["_id"])  # serialize ObjectId
	return JSONResponse(content=updated)


@app.get("/")
def root():
	return {"status": "ok", "message": "FastAPIMongoAPI is running"}


