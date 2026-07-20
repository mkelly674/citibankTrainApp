from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

class CustomerRoutes:
    def get_customer_accounts(username):
        return []
    def get_deposit(username, account_type):
        return {}
    def get_withdraw(username, account_type):
        return {}
    def get_transfer(username):
        return {}
    
customerRoutes = CustomerRoutes()

@app.route("/api/customers/<username>/accounts", methods=["GET"])
def get_customer_accounts(username):
    return jsonify(customerRoutes.get_customer_accounts(username))