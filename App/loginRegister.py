from flask import jsonify, request
from pymongo.errors import PyMongoError
from flask_bcrypt import Bcrypt
from datetime import datetime, timezone


bcrypt = Bcrypt()

def login_registration_routes(app, get_accounts_collection, get_users_collection, serialize_account):
    bcrypt.init_app(app)

    @app.route("/api/customers/register", methods=["POST"])
    def register_customer():
        """Register a new customer account."""
        payload = request.get_json(silent=True) or {}
        name = payload.get("name")
        email = (payload.get("email") or "").strip().lower()
        password = payload.get("password")

        if not email or not password:
            return jsonify({"status": "error", "message": "email, and password are required"}), 400

        try:
            collection = get_users_collection()
            existing_user = collection.find_one({"email": email})
            if existing_user:
                return jsonify({"status": "error", "message": "Email already exists"}), 400

            new_account = {
                "account_id": collection.count_documents({}) + 1,
                "name": name,
                "email": email,
                "created_at": datetime.now(timezone.utc),
                "password": bcrypt.generate_password_hash(password).decode("utf-8"), 
            }
            collection.insert_one(new_account)
            newCollection = get_accounts_collection()
            newCollection.insert_many(
                [
                    {
                        "account_id": new_account["account_id"],
                        "owner_username": new_account["name"],
                        "account_type": "checking",
                        "balance": 0.0,
                    },
                    {
                        "account_id": new_account["account_id"],
                        "owner_username": new_account["name"],
                        "account_type": "savings",
                        "balance": 0.0,
                    },
                ]
            )


            return "", 201
        except PyMongoError as exc:
            return jsonify({"status": "error", "message": f"MongoDB connection failed: {exc}"}), 500

    @app.route("/api/customers/login", methods=["POST"])
    def login_customer():
        """Authenticate a customer using email and bcrypt-hashed password."""
        payload = request.get_json(silent=True) or {}
        email = (payload.get("email") or "").strip().lower()
        password = payload.get("password")

        if not email or not password:
            return jsonify({"status": "error", "message": "email and password are required"}), 400

        try:
            collection = get_users_collection()
            user = collection.find_one({"email": email})

            # Use a generic message to avoid exposing whether email exists.
            if not user:
                return jsonify({"status": "error", "message": "Invalid email or password"}), 401

            stored_hash = user.get("password")
            if not stored_hash or not bcrypt.check_password_hash(stored_hash, password):
                return jsonify({"status": "error", "message": "Invalid email or password"}), 401

            return jsonify(
                {
                    "status": "success",
                    "message": "Login successful",
                    "user": {
                        "account_id": user.get("account_id"),
                        "name": user.get("name"),
                        "email": user.get("email"),
                    },
                }
            ), 200
        except (ValueError, TypeError):
            return jsonify({"status": "error", "message": "Invalid credentials format"}), 401
        except PyMongoError as exc:
            return jsonify({"status": "error", "message": f"MongoDB connection failed: {exc}"}), 500
        
    