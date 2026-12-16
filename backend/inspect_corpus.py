
from dotenv import load_dotenv
from pymongo import MongoClient
import os

load_dotenv()

client = MongoClient(os.getenv("MONGODB_URI"))
collection = client[os.getenv("DB_NAME")][os.getenv("COLLECTION_NAME")]

print("\nGENRES")
for item in sorted(collection.distinct("genre")):
    print("-", item)

print("\nKEYWORDS")
keywords = sorted({
    keyword
    for document in collection.find({}, {"keywords": 1})
    for keyword in document.get("keywords", [])
})
for item in keywords:
    print("-", item)

print("\nSAMPLE BOOKS")
for document in collection.find(
    {},
    {"_id": 0, "book_id": 1, "book_title": 1,
     "genre": 1, "keywords": 1, "description": 1}
).limit(10):
    print("\n", document)

client.close()
