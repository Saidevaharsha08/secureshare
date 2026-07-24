from pymongo import MongoClient

client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["secure_transfer"]

files = db["files"]
logs = db["logs"]
devices = db["devices"]
users = db["users"]