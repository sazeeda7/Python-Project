from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "customers.json")


def load_customers():
    """Load customers from JSON file."""
    with open(DATA_FILE, "r") as f:
        return json.load(f)


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200


@app.route("/api/customers", methods=["GET"])
def get_customers():
    """Get paginated list of customers."""
    try:
        customers = load_customers()
        
        # Get pagination params
        page = request.args.get("page", 1, type=int)
        limit = request.args.get("limit", 10, type=int)
        
        # Validate params
        if page < 1:
            page = 1
        if limit < 1:
            limit = 10
        
        total = len(customers)
        
        # Calculate pagination
        start = (page - 1) * limit
        end = start + limit
        paginated_customers = customers[start:end]
        
        return jsonify({
            "data": paginated_customers,
            "total": total,
            "page": page,
            "limit": limit
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/customers/<customer_id>", methods=["GET"])
def get_customer(customer_id):
    """Get single customer by ID."""
    try:
        customers = load_customers()
        
        customer = next(
            (c for c in customers if c["customer_id"] == customer_id),
            None
        )
        
        if customer:
            return jsonify(customer), 200
        else:
            return jsonify({"error": "Customer not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
