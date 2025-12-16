from flask import Flask, render_template, request, redirect, url_for, session, flash
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId
from datetime import datetime

app = Flask(__name__)
app.secret_key = "shoplane_super_secret_key"  # single secret key

# ---------------- MongoDB ----------------
MONGO_URI = "mongodb+srv://shoplane_user:7N80tOcQhsr4N6J5@cluster0.k16snlz.mongodb.net/?appName=Cluster0"
client = MongoClient(MONGO_URI)
db = client["shoplane"]
users = db["users"]

# ---------------- Home ----------------
@app.route("/")
def home():
    return redirect(url_for("login"))

# ---------------- Register ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phonenumber"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        users.insert_one({
            "name": name,
            "email": email,
            "phonenumber": phone,
            "password": hashed_password,
            "role": "user"
        })

        return redirect(url_for("login"))

    return render_template("register.html")

# ---------------- Login ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = users.find_one({"email": email})

        if user and check_password_hash(user["password"], password):
            session["user_id"] = str(user["_id"])
            session["email"] = user["email"]
            return redirect(url_for("products_page"))
        else:
            flash("Invalid email or password")

    return render_template("login.html")

# ---------------- Dashboard ----------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return f"""
    <h2>Welcome to Shoplane 🎉</h2>
    <p>Logged in as: {session['email']}</p>
    <a href='/products'>View Products</a><br>
    <a href='/cart'>View Cart</a><br>
    <a href='/orders'>Your Orders</a><br>
    <a href='/logout'>Logout</a>
    """

# ---------------- Logout ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- Products Page ----------------
@app.route("/products")
def products_page():
    category = request.args.get("category")

    if category:
        all_products = list(db["products"].find({"category": category}))
    else:
        all_products = list(db["products"].find())

    categories = db["products"].distinct("category")

    for p in all_products:
        p["_id"] = str(p["_id"])

    return render_template(
        "products.html",
        products=all_products,
        categories=categories,
        selected_category=category
    )

# ---------------- Product Detail ----------------
@app.route("/product/<product_id>")
def product_detail(product_id):
    product = get_product_by_id(product_id)
    if not product:
        return "Product not found", 404

    return render_template("product_detail.html", product=product)

# ---------------- Add to Cart ----------------
@app.route("/add_to_cart/<product_id>")
def add_to_cart(product_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    cart_item = db["carts"].find_one({"user_id": user_id, "product_id": ObjectId(product_id)})

    if cart_item:
        db["carts"].update_one({"_id": cart_item["_id"]}, {"$inc": {"quantity": 1}})
    else:
        db["carts"].insert_one({"user_id": user_id, "product_id": ObjectId(product_id), "quantity": 1})

    return redirect(url_for("products_page"))

# ---------------- Cart Page ----------------
@app.route("/cart")
def cart():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    cart_items = list(db["carts"].find({"user_id": user_id}))

    products_in_cart = []
    total_price = 0

    for item in cart_items:
        product = db["products"].find_one({"_id": item["product_id"]})
        if product:
            quantity = item.get("quantity", 1)
            item_total = product["price"] * quantity
            total_price += item_total
            products_in_cart.append({
                "_id": str(product["_id"]),
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
                "image_url": product["image_url"],
                "total": item_total
            })

    return render_template("cart.html", cart=products_in_cart, total_price=total_price)

# ---------------- Update Cart ----------------
@app.route("/update_cart/<product_id>/<action>")
def update_cart(product_id, action):
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    cart_item = db["carts"].find_one({"user_id": user_id, "product_id": ObjectId(product_id)})

    if not cart_item:
        return redirect(url_for("cart"))

    if action == "increase":
        db["carts"].update_one({"_id": cart_item["_id"]}, {"$inc": {"quantity": 1}})
    elif action == "decrease":
        if cart_item["quantity"] > 1:
            db["carts"].update_one({"_id": cart_item["_id"]}, {"$inc": {"quantity": -1}})
        else:
            db["carts"].delete_one({"_id": cart_item["_id"]})
    elif action == "remove":
        db["carts"].delete_one({"_id": cart_item["_id"]})

    return redirect(url_for("cart"))

# ---------------- Checkout ----------------
@app.route("/checkout")
def checkout():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    cart_items = list(db["carts"].find({"user_id": user_id}))

    if not cart_items:
        return "<h2>Your cart is empty. Add some products first!</h2><a href='/products'>Back to Products</a>"

    products_in_cart = []
    total_price = 0
    for item in cart_items:
        product = db["products"].find_one({"_id": item["product_id"]})
        if product:
            quantity = item.get("quantity", 1)
            item_total = product["price"] * quantity
            total_price += item_total
            products_in_cart.append({
                "product_id": str(product["_id"]),
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
                "total": item_total
            })

    return render_template("checkout.html", cart=products_in_cart, total_price=total_price)

# ---------------- Pay and Place Order ----------------
@app.route("/pay_and_place_order", methods=["POST"])
def pay_and_place_order():
    if "user_id" not in session:
        return redirect(url_for("login"))

    # Simulate payment success
    payment_success = True

    if payment_success:
        return redirect(url_for("place_order"))
    else:
        return "<h2>Payment failed. Try again.</h2><a href='/checkout'>Back to Checkout</a>"

# ---------------- Place Order ----------------
@app.route("/place_order", methods=["POST"])
def place_order():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    cart_items = list(db["carts"].find({"user_id": user_id}))

    if not cart_items:
        return "<h2>Your cart is empty!</h2><a href='/products'>Back to Products</a>"

    order_products = []
    total_price = 0
    for item in cart_items:
        product = db["products"].find_one({"_id": ObjectId(item["product_id"])})
        if product:
            quantity = item.get("quantity", 1)
            item_total = product["price"] * quantity
            total_price += item_total
            order_products.append({
                "product_id": str(product["_id"]),
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
                "total": item_total
            })

    order = {
        "user_id": user_id,
        "products": order_products,
        "total_price": total_price,
        "status": "Placed",
        "created_at": datetime.utcnow()
    }

    db["orders"].insert_one(order)
    db["carts"].delete_many({"user_id": user_id})

    return "<h2>Order placed successfully! 🎉</h2><a href='/products'>Continue Shopping</a>"

# ---------------- Orders Page ----------------
@app.route("/orders")
def orders_page():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    orders = list(db["orders"].find({"user_id": user_id}).sort("created_at", -1))

    for order in orders:
        for product in order["products"]:
            product["product_id"] = str(product["product_id"])
        order["created_at_str"] = order["created_at"].strftime("%d %b %Y %H:%M:%S")

    return render_template("orders.html", orders=orders)

# ---------------- Wishlist ----------------
@app.route("/add_to_wishlist/<product_id>")
def add_to_wishlist(product_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    db["wishlist"].update_one(
        {
            "user_id": session["user_id"],
            "product_id": ObjectId(product_id)
        },
        {"$set": {"added_at": datetime.utcnow()}},
        upsert=True
    )

    return redirect(url_for("products_page"))

@app.route("/wishlist")
def wishlist():
    if "user_id" not in session:
        return redirect(url_for("login"))

    items = db["wishlist"].find({"user_id": session["user_id"]})
    products = []

    for item in items:
        product = db["products"].find_one({"_id": item["product_id"]})
        if product:
            product["_id"] = str(product["_id"])
            products.append(product)

    return render_template("wishlist.html", products=products)

# ---------------- Cart Count ----------------
@app.context_processor
def cart_count():
    if "user_id" in session:
        count = db["carts"].count_documents({"user_id": session["user_id"]})
    else:
        count = 0
    return dict(cart_count=count)

# ---------------- Get Product By ID ----------------
def get_product_by_id(product_id):
    try:
        product = db["products"].find_one({"_id": ObjectId(product_id)})
        if product:
            product["_id"] = str(product["_id"])
            return product
    except:
        return None
    return None

# ---------------- Mens Category ----------------
@app.route("/mens")
def mens():
    mens_products = list(db["products"].find({"category": "Men"}))
    for p in mens_products:
        p["_id"] = str(p["_id"])
    return render_template("mens.html", mens_products=mens_products)


# --------------------Womens category-------------------------------
@app.route("/womens")
def womens():
    womens_products = list(db["products"].find({"category": "Women"}))
    for p in womens_products:
        p["_id"] = str(p["_id"])
    return render_template("womens.html", womens_products=womens_products)

# --------------------------wishlist------------------------------------





# ---------------- Run App ----------------
if __name__ == "__main__":
    app.run(debug=True)
