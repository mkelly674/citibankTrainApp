import os
from pathlib import Path

from flask import Flask, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from .Admin import register_admin_routes
from .loginRegister import login_registration_routes
from .customer import register_customer_routes

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parent.parent

def load_env_file(path: Path):
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


# Load variables from root .env first, then App/.env.
load_env_file(PROJECT_ROOT / ".env")
load_env_file(CURRENT_FILE.parent / ".env")

app.config["MONGO_URI"] = os.getenv("MONGO_URI")
app.config["MONGO_DBNAME"] = os.getenv("MONGO_DBNAME")

if not app.config["MONGO_URI"] or not app.config["MONGO_DBNAME"]:
    raise RuntimeError(
        "Missing MONGO_URI or MONGO_DBNAME. "
        "Set them in a .env file or your environment before starting the app."
    )

jwt_secret = os.getenv("JWT_SECRET_KEY", "")
if len(jwt_secret) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be set in the environment and be at least 32 characters long."
    )


def get_db():
    client = MongoClient(app.config["MONGO_URI"], serverSelectionTimeoutMS=2000)
    return client[app.config["MONGO_DBNAME"]]


def get_accounts_collection():
    return get_db()["accounts"]

def get_users_collection():
    return get_db()["users"]

def get_refresh_tokens_collection():
    return get_db()["refresh_tokens"]

def serialize_account(account):
    if account is None:
        return None

    account_copy = dict(account)
    if "_id" in account_copy:
        account_copy["_id"] = str(account_copy["_id"])
    return account_copy


def seed_default_accounts():
    try:
        collection = get_accounts_collection()
        if collection.count_documents({}) == 0:
            result = collection.insert_many(
                [
                    {
                        "account_id": 1001,
                        "owner_username": "rohit",
                        "account_type": "checking",
                        "balance": 0.0,
                    },
                    {
                        "account_id": 1002,
                        "owner_username": "rohit",
                        "account_type": "savings",
                        "balance": 0.0,
                    },
                    {
                        "account_id": 1003,
                        "owner_username": "mohit",
                        "account_type": "checking",
                        "balance": 0.0,
                    },
                ]
            )
            return {
                "status": "success",
                "inserted_count": len(result.inserted_ids),
                "message": "Default accounts inserted",
            }
        return {
            "status": "success",
            "inserted_count": 0,
            "message": "Seeding skipped because accounts already exist",
        }
    except PyMongoError:
        return {
            "status": "error",
            "inserted_count": 0,
            "message": "MongoDB connection failed while seeding",
        }


seed_default_accounts()
register_admin_routes(app, get_accounts_collection, serialize_account, seed_default_accounts)
register_customer_routes(app, get_accounts_collection, serialize_account)
login_registration_routes(app, get_accounts_collection, get_users_collection, serialize_account, get_refresh_tokens_collection)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
