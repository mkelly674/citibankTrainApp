from flask import jsonify, request
from pymongo.errors import PyMongoError

from .auth import require_admin


def register_admin_routes(app, get_accounts_collection, serialize_account, seed_default_accounts):
	@app.route("/api/admin/accounts/seed", methods=["GET","POST"])
	@require_admin
	def seed_accounts():
		result = seed_default_accounts()
		if result.get("status") == "error":
			return jsonify(result), 500
		return jsonify(result)

	@app.route("/api/admin/accounts", methods=["GET"])
	@require_admin
	def get_all_accounts():
		try:
			collection = get_accounts_collection()
			accounts = list(
				collection.find(
					{},
					{
						"_id": 1,
						"account_id": 1,
						"owner_username": 1,
						"account_type": 1,
						"balance": 1,
					},
				)
			)
			return jsonify({
				"status": "success",
				"accounts": [serialize_account(account) for account in accounts],
			})
		except PyMongoError as exc:
			return jsonify({
				"status": "error",
				"message": f"MongoDB connection failed: {exc}",
			}), 500

	@app.route("/api/admin/accounts/<account_id>", methods=["DELETE"])
	@require_admin
	def delete_account(account_id):
		try:
			numeric_account_id = int(account_id)
		except ValueError:
			return jsonify({
				"status": "error",
				"message": "Account ID must be a number",
			}), 400

		try:
			collection = get_accounts_collection()
			result = collection.delete_one({"account_id": numeric_account_id})
			if result.deleted_count == 0:
				return jsonify({
					"status": "error",
					"message": "Account not found",
				}), 404

			return jsonify({
				"status": "success",
				"message": "Account deleted",
				"account_id": numeric_account_id,
			})
		except PyMongoError as exc:
			return jsonify({
				"status": "error",
				"message": f"MongoDB connection failed: {exc}",
			}), 500

	@app.route("/api/admin/accounts/<account_id>/balance", methods=["PUT"])
	@require_admin
	def change_account_balance(account_id):
		try:
			numeric_account_id = int(account_id)
		except ValueError:
			return jsonify({
				"status": "error",
				"message": "Account ID must be a number",
			}), 400

		payload = request.get_json(silent=True) or {}
		new_balance = payload.get("balance")

		if new_balance is None:
			return jsonify({
				"status": "error",
				"message": "Balance is required",
			}), 400

		try:
			new_balance = float(new_balance)
		except (TypeError, ValueError):
			return jsonify({
				"status": "error",
				"message": "Balance must be a valid number",
			}), 400

		try:
			collection = get_accounts_collection()
			result = collection.update_one(
				{"account_id": numeric_account_id},
				{"$set": {"balance": new_balance}},
			)

			if result.matched_count == 0:
				return jsonify({
					"status": "error",
					"message": "Account not found",
				}), 404

			updated_account = collection.find_one(
				{"account_id": numeric_account_id},
				{
					"_id": 1,
					"account_id": 1,
					"owner_username": 1,
					"account_type": 1,
					"balance": 1,
				},
			)

			return jsonify({
				"status": "success",
				"message": "Balance updated",
				"account": serialize_account(updated_account),
			})
		except PyMongoError as exc:
			return jsonify({
				"status": "error",
				"message": f"MongoDB connection failed: {exc}",
			}), 500

