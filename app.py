"""RESTful Inventory Management API built with Flask and SQLite."""

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# SQLite database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///inventory.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


class Product(db.Model):
    """Database model representing an inventory product."""

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "quantity": self.quantity,
            "price": self.price,
        }


with app.app_context():
    db.create_all()


@app.route("/products", methods=["GET"])
def get_products():
    """Return all products in the inventory."""
    products = Product.query.all()
    return jsonify([p.to_dict() for p in products])


@app.route("/products/<int:id>", methods=["GET"])
def get_product(id):
    """Return a single product by ID."""
    product = Product.query.get_or_404(id)
    return jsonify(product.to_dict())


@app.route("/products", methods=["POST"])
def add_product():
    """Create a new product after validating required fields."""
    data = request.get_json(silent=True) or {}
    missing = [field for field in ("name", "quantity", "price") if field not in data]
    if missing:
        return jsonify({"error": f"Missing required field(s): {', '.join(missing)}"}), 400

    try:
        name = str(data["name"]).strip()
        quantity = int(data["quantity"])
        price = float(data["price"])
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid field types for name, quantity, or price"}), 400

    if not name or quantity < 0 or price < 0:
        return jsonify({"error": "Name must be non-empty and quantity/price non-negative"}), 400

    new_product = Product(name=name, quantity=quantity, price=price)
    db.session.add(new_product)
    db.session.commit()
    return jsonify(new_product.to_dict()), 201


@app.route("/products/<int:id>", methods=["PUT"])
def update_product(id):
    """Update an existing product's fields."""
    product = Product.query.get_or_404(id)
    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "Request body must contain JSON fields to update"}), 400

    try:
        if "name" in data:
            name = str(data["name"]).strip()
            if not name:
                return jsonify({"error": "Name cannot be empty"}), 400
            product.name = name
        if "quantity" in data:
            quantity = int(data["quantity"])
            if quantity < 0:
                return jsonify({"error": "Quantity must be non-negative"}), 400
            product.quantity = quantity
        if "price" in data:
            price = float(data["price"])
            if price < 0:
                return jsonify({"error": "Price must be non-negative"}), 400
            product.price = price
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid field types in update payload"}), 400

    db.session.commit()
    return jsonify(product.to_dict())


@app.route("/products/<int:id>", methods=["DELETE"])
def delete_product(id):
    """Delete a product by ID."""
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({"message": f"Product {id} deleted"})


if __name__ == "__main__":
    app.run(debug=True)
