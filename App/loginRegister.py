from flask import jsonify, request
from pymongo.errors import PyMongoError
from flask_bcrypt import Bcrypt
from datetime import datetime, timezone

from .auth import create_access_token, create_refresh_token, decode_refresh_token


bcrypt = Bcrypt()


def login_registration_routes(
    app,
    get_accounts_collection,
    get_users_collection,
    serialize_account,
    get_refresh_tokens_collection,
):
    bcrypt.init_app(app)
    @app.route("/api/register", methods=["POST"])
    def register_customer():
        """Register a new customer account."""
        payload = request.get_json(silent=True) or {}
        name = payload.get("name")
        email = (payload.get("email") or "").strip().lower()
        password = payload.get("password")
        role = payload.get("role")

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
                "role": role if role in ["customer", "admin"] else "customer",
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
        """Authenticate a customer; returns a short-lived access token and a refresh token."""
        payload = request.get_json(silent=True) or {}
        email = (payload.get("email") or "").strip().lower()
        password = payload.get("password")

        if not email or not password:
            return jsonify({"status": "error", "message": "email and password are required"}), 400

        try:
            collection = get_users_collection()
            user = collection.find_one({"email": email})

            # Use a generic message to avoid exposing whether the email exists.
            if not user:
                return jsonify({"status": "error", "message": "Invalid email or password"}), 401

            stored_hash = user.get("password")
            if not stored_hash or not bcrypt.check_password_hash(stored_hash, password):
                return jsonify({"status": "error", "message": "Invalid email or password"}), 401

            user_data = {
                "email": user["email"],
                "name": user.get("name", ""),
                "account_id": user.get("account_id"),
                "role": user.get("role", "customer"),
            }
            access_token = create_access_token(user_data)
            refresh_token = create_refresh_token(user_data, get_refresh_tokens_collection())

            return jsonify(
                {
                    "status": "success",
                    "message": "Login successful",
                    "access_token": access_token,
                    "refresh_token": refresh_token,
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

    @app.route("/api/auth/refresh", methods=["POST"])
    def refresh_tokens():
        """Exchange a valid refresh token for a new access token and rotated refresh token."""
        body = request.get_json(silent=True) or {}
        raw_token = body.get("refresh_token", "")
        if not raw_token:
            return jsonify({"status": "error", "message": "refresh_token is required"}), 400

        rt_payload, err_msg = decode_refresh_token(raw_token)
        if err_msg:
            return jsonify({"status": "error", "message": err_msg}), 401

        try:
            rt_col = get_refresh_tokens_collection()
            stored = rt_col.find_one({"jti": rt_payload["jti"]})

            if not stored or stored.get("revoked"):
                return jsonify({"status": "error", "message": "Refresh token is invalid or revoked"}), 401

            # Revoke the used token immediately (single-use rotation).
            rt_col.update_one({"jti": rt_payload["jti"]}, {"$set": {"revoked": True}})

            users_col = get_users_collection()
            user = users_col.find_one({"email": rt_payload["sub"]})
            if not user:
                return jsonify({"status": "error", "message": "User not found"}), 401

            user_data = {
                "email": user["email"],
                "name": user.get("name", ""),
                "account_id": user.get("account_id"),
                "role": user.get("role", "customer"),
            }
            new_access_token = create_access_token(user_data)
            new_refresh_token = create_refresh_token(user_data, rt_col)

            return jsonify({
                "status": "success",
                "access_token": new_access_token,
                "refresh_token": new_refresh_token,
                "token_type": "Bearer",
                "expires_in": 900,
            }), 200

        except PyMongoError as exc:
            return jsonify({"status": "error", "message": f"MongoDB connection failed: {exc}"}), 500

    @app.route("/api/auth/logout", methods=["POST"])
    def logout():
        """Revoke the supplied refresh token, ending the session."""
        body = request.get_json(silent=True) or {}
        raw_token = body.get("refresh_token", "")
        if not raw_token:
            return jsonify({"status": "error", "message": "refresh_token is required"}), 400

        rt_payload, err_msg = decode_refresh_token(raw_token)
        if err_msg:
            # Token is already invalid — treat as a successful logout.
            return "", 204

        try:
            rt_col = get_refresh_tokens_collection()
            rt_col.update_one({"jti": rt_payload["jti"]}, {"$set": {"revoked": True}})
            return "", 204
        except PyMongoError as exc:
            return jsonify({"status": "error", "message": f"MongoDB connection failed: {exc}"}), 500
        
    
