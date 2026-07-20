from flask import g, jsonify, request
from pymongo.errors import PyMongoError

from .auth import require_auth


def register_customer_routes(app, get_accounts_collection, serialize_account):
    def _owns_resource(username: str) -> bool:
        """Return True if the authenticated user may access this username's resources."""
        user = g.current_user
        return user.get("name") == username or user.get("role") == "admin"

    account_type_aliases = {
        "checking": "checking",
        "current": "checking",
        "savings": "savings",
        "saving": "savings",
    }

    def normalize_account_type(account_type):
        if not account_type:
            return None
        return account_type_aliases.get(str(account_type).strip().lower())

    @app.route("/api/customers/<username>/accounts", methods=["GET"])
    @require_auth
    def get_customer_accounts(username):
        """Return balances for all accounts belonging to the customer."""
        if not _owns_resource(username):
            return jsonify({"status": "error", "message": "Access denied"}), 403
        try:
            collection = get_accounts_collection()
            accounts = list(
                collection.find(
                    {"owner_username": username},
                    {
                        "_id": 1,
                        "account_id": 1,
                        "owner_username": 1,
                        "account_type": 1,
                        "balance": 1,
                    },
                )
            )
            if not accounts:
                return jsonify({
                    "status": "error",
                    "message": "No accounts found for this customer",
                }), 404

            return jsonify({
                "status": "success",
                "accounts": [serialize_account(a) for a in accounts],
            })
        except PyMongoError as exc:
            return jsonify({
                "status": "error",
                "message": f"MongoDB connection failed: {exc}",
            }), 500

    @app.route("/api/customers/<username>/balance", methods=["GET"])
    @require_auth
    def get_customer_balance(username):
        """Return account balances and total available balance for a customer."""
        if not _owns_resource(username):
            return jsonify({"status": "error", "message": "Access denied"}), 403
        try:
            collection = get_accounts_collection()
            accounts = list(
                collection.find(
                    {"owner_username": username},
                    {
                        "_id": 1,
                        "account_id": 1,
                        "owner_username": 1,
                        "account_type": 1,
                        "balance": 1,
                    },
                )
            )

            if not accounts:
                return jsonify({
                    "status": "error",
                    "message": "No accounts found for this customer",
                }), 404

            total_balance = sum(float(account.get("balance", 0) or 0) for account in accounts)
            return jsonify({
                "status": "success",
                "username": username,
                "total_balance": total_balance,
                "accounts": [serialize_account(a) for a in accounts],
            }), 200
        except PyMongoError as exc:
            return jsonify({
                "status": "error",
                "message": f"MongoDB connection failed: {exc}",
            }), 500

    @app.route("/api/customers/<username>/accounts/<account_type>/balance", methods=["GET"])
    @require_auth
    def get_account_balance(username, account_type):
        """Return balance for one account type (checking/current/savings)."""
        if not _owns_resource(username):
            return jsonify({"status": "error", "message": "Access denied"}), 403
        normalized_account_type = normalize_account_type(account_type)
        if not normalized_account_type:
            return jsonify({
                "status": "error",
                "message": "account_type must be checking/current or savings",
            }), 400

        try:
            collection = get_accounts_collection()
            account = collection.find_one(
                {"owner_username": username, "account_type": normalized_account_type},
                {
                    "_id": 1,
                    "account_id": 1,
                    "owner_username": 1,
                    "account_type": 1,
                    "balance": 1,
                },
            )
            if account is None:
                return jsonify({"status": "error", "message": "Account not found"}), 404

            return jsonify({"status": "success", "account": serialize_account(account)}), 200
        except PyMongoError as exc:
            return jsonify({"status": "error", "message": f"MongoDB connection failed: {exc}"}), 500

    @app.route("/api/customers/<username>/accounts/<account_type>/deposit", methods=["POST"])
    @require_auth
    def deposit(username, account_type):
        """Deposit an amount into the specified account type (checking or savings)."""
        if not _owns_resource(username):
            return jsonify({"status": "error", "message": "Access denied"}), 403
        normalized_account_type = normalize_account_type(account_type)
        if not normalized_account_type:
            return jsonify({
                "status": "error",
                "message": "account_type must be 'checking' or 'savings'",
            }), 400

        payload = request.get_json(silent=True) or {}
        amount = payload.get("amount")

        if amount is None:
            return jsonify({"status": "error", "message": "amount is required"}), 400

        try:
            amount = float(amount)
        except (TypeError, ValueError):
            return jsonify({"status": "error", "message": "amount must be a valid number"}), 400

        if amount <= 0:
            return jsonify({"status": "error", "message": "amount must be greater than zero"}), 400

        try:
            collection = get_accounts_collection()
            result = collection.update_one(
                {"owner_username": username, "account_type": normalized_account_type},
                {"$inc": {"balance": amount}},
            )

            if result.matched_count == 0:
                return jsonify({
                    "status": "error",
                    "message": "Account not found",
                }), 404

            updated = collection.find_one(
                {"owner_username": username, "account_type": normalized_account_type},
                {"_id": 1, "account_id": 1, "owner_username": 1, "account_type": 1, "balance": 1},
            )
            return jsonify({
                "status": "success",
                "message": f"Deposited ${amount:.2f}",
                "account": serialize_account(updated),
            }), 200
        except PyMongoError as exc:
            return jsonify({"status": "error", "message": f"MongoDB connection failed: {exc}"}), 500

    @app.route("/api/customers/<username>/accounts/<account_type>/withdraw", methods=["POST"])
    @require_auth
    def withdraw(username, account_type):
        """Withdraw an amount from the specified account type (checking or savings)."""
        if not _owns_resource(username):
            return jsonify({"status": "error", "message": "Access denied"}), 403
        normalized_account_type = normalize_account_type(account_type)
        if not normalized_account_type:
            return jsonify({
                "status": "error",
                "message": "account_type must be checking/current or savings",
            }), 400

        payload = request.get_json(silent=True) or {}
        amount = payload.get("amount")

        if amount is None:
            return jsonify({"status": "error", "message": "amount is required"}), 400

        try:
            amount = float(amount)
        except (TypeError, ValueError):
            return jsonify({"status": "error", "message": "amount must be a valid number"}), 400

        if amount <= 0:
            return jsonify({"status": "error", "message": "amount must be greater than zero"}), 400

        try:
            collection = get_accounts_collection()
            account = collection.find_one(
                {"owner_username": username, "account_type": normalized_account_type},
                {"balance": 1},
            )

            if account is None:
                return jsonify({"status": "error", "message": "Account not found"}), 404

            if account["balance"] < amount:
                return jsonify({
                    "status": "error",
                    "message": "Insufficient funds",
                    "current_balance": account["balance"],
                }), 400

            collection.update_one(
                {"owner_username": username, "account_type": normalized_account_type},
                {"$inc": {"balance": -amount}},
            )

            updated = collection.find_one(
                {"owner_username": username, "account_type": normalized_account_type},
                {"_id": 1, "account_id": 1, "owner_username": 1, "account_type": 1, "balance": 1},
            )
            return jsonify({
                "status": "success",
                "message": f"Withdrew ${amount:.2f}",
                "account": serialize_account(updated),
            })
        except PyMongoError as exc:
            return jsonify({"status": "error", "message": f"MongoDB connection failed: {exc}"}), 500

    @app.route("/api/customers/<username>/accounts/transfer", methods=["POST"])
    @app.route("/api/customers/<username>/transfer", methods=["POST"])
    @require_auth
    def transfer(username):
        """Transfer an amount between a customer's checking and savings accounts."""
        if not _owns_resource(username):
            return jsonify({"status": "error", "message": "Access denied"}), 403
        payload = request.get_json(silent=True) or {}
        from_type = normalize_account_type(payload.get("from_account_type"))
        to_type = normalize_account_type(payload.get("to_account_type"))
        amount = payload.get("amount")

        if not from_type or not to_type:
            return jsonify({
                "status": "error",
                "message": "from_account_type and to_account_type must be checking/current or savings",
            }), 400

        if from_type == to_type:
            return jsonify({
                "status": "error",
                "message": "from_account_type and to_account_type must be different",
            }), 400

        if amount is None:
            return jsonify({"status": "error", "message": "amount is required"}), 400

        try:
            amount = float(amount)
        except (TypeError, ValueError):
            return jsonify({"status": "error", "message": "amount must be a valid number"}), 400

        if amount <= 0:
            return jsonify({"status": "error", "message": "amount must be greater than zero"}), 400

        try:
            collection = get_accounts_collection()
            source = collection.find_one(
                {"owner_username": username, "account_type": from_type},
                {"balance": 1},
            )
            destination = collection.find_one(
                {"owner_username": username, "account_type": to_type},
                {"balance": 1},
            )

            if source is None:
                return jsonify({"status": "error", "message": f"Source {from_type} account not found"}), 404
            if destination is None:
                return jsonify({"status": "error", "message": f"Destination {to_type} account not found"}), 404

            if source["balance"] < amount:
                return jsonify({
                    "status": "error",
                    "message": "Insufficient funds in source account",
                    "current_balance": source["balance"],
                }), 400

            collection.update_one(
                {"owner_username": username, "account_type": from_type},
                {"$inc": {"balance": -amount}},
            )
            collection.update_one(
                {"owner_username": username, "account_type": to_type},
                {"$inc": {"balance": amount}},
            )

            updated_accounts = list(
                collection.find(
                    {"owner_username": username, "account_type": {"$in": [from_type, to_type]}},
                    {"_id": 1, "account_id": 1, "owner_username": 1, "account_type": 1, "balance": 1},
                )
            )
            return jsonify({
                "status": "success",
                "message": f"Transferred ${amount:.2f} from {from_type} to {to_type}",
                "accounts": [serialize_account(a) for a in updated_accounts],
            })
        except PyMongoError as exc:
            return jsonify({"status": "error", "message": f"MongoDB connection failed: {exc}"}), 500
