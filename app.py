from flask import Flask, render_template, request, redirect,url_for, jsonify
from ai_model import analyze_expiry
from dotenv import load_dotenv
import os
from datetime import datetime
import qrcode
import easyocr
import re
import uuid
from groq import Groq
from database import get_connection
from ml_model import predict_demand
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

# =========================================================
# CONFIGURATION
# =========================================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is missing from .env")

client = Groq(
    api_key=GROQ_API_KEY
)

app = Flask(__name__)
READER = easyocr.Reader(["en"], gpu=False)

DATE_PATTERN = r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}[/-]\d{2,4}|[A-Za-z]{3,9}\s*\d{2,4})\b"
BEST_BEFORE_PATTERN = r"\bBEST\s*BEFORE\s*(\d{1,2})\s*(MONTHS?|DAYS?|WEEKS?)\b"


# =========================================================
# DATE CONVERSION
# =========================================================


def convert_to_mysql_date(date_value):
    if not date_value:
        return None

    date_value = str(date_value).strip().upper()

    if not date_value:
        return None

    # Remove ordinal suffix: 4TH MAR 2030 -> 4 MAR 2030
    date_value = re.sub(
        r"(\d{1,2})(ST|ND|RD|TH)\b",
        r"\1",
        date_value
    )

    date_value = date_value.replace(",", "")
    date_value = re.sub(r"\s+", " ", date_value).strip()

    # Month-Year formats
    month_year_formats = [
        (r"^(\d{1,2})[/.-](\d{4})$", "MY"),
        (r"^(\d{4})[/.-](\d{1,2})$", "YM"),
    ]

    for pattern, order in month_year_formats:
        match = re.fullmatch(pattern, date_value)

        if match:
            first, second = map(int, match.groups())

            if order == "MY":
                month, year = first, second
            else:
                year, month = first, second

            try:
                datetime(year, month, 1)
                return f"{month:02d}/{year}"
            except ValueError:
                return None

    # Full date formats (Indian DD/MM/YYYY convention)
    formats = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d.%m.%Y",
        "%d/%m/%y",
        "%d-%m-%y",
        "%d.%m.%y",
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y.%m.%d",
        "%d %B %Y",
        "%d %b %Y",
        "%B %d %Y",
        "%b %d %Y",
    ]

    for fmt in formats:
        try:
            parsed_date = datetime.strptime(date_value, fmt)
            return parsed_date.strftime("%d/%m/%Y")
        except ValueError:
            continue

    return None


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    return render_template("index.html")


# =========================================================
# REGISTER
# =========================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users
            (username, email, password, role)
            VALUES (%s, %s, %s, %s)
        """, (
            username,
            email,
            password,
            role
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# =========================================================
# LOGIN
# =========================================================

# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            return "Please enter Email and Password", 400

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM users
            WHERE email=%s
            AND password=%s
            """,
            (email, password)
        )

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            return redirect("/dashboard")
        else:
            return "Invalid Email or Password"

    return render_template("login.html")


# =========================================================
# PRODUCTS
# =========================================================

@app.route("/products", methods=["GET"])
def products():

    conn = get_connection()
    cursor = conn.cursor()

    search = request.args.get(
        "search",
        ""
    ).strip()

    if search:

        cursor.execute("""
            SELECT
                id,
                product_name,
                quantity,
                price,
                manufacturing_date,
                expiry_date,
                supplier,
                net_weight,
                qr_code
            FROM products
            WHERE product_name LIKE %s
            ORDER BY id DESC
        """, (
            "%" + search + "%",
        ))

    else:

        cursor.execute("""
            SELECT
                id,
                product_name,
                quantity,
                price,
                manufacturing_date,
                expiry_date,
                supplier,
                net_weight,
                qr_code
            FROM products
            ORDER BY id DESC
        """)

    products = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "products.html",
        products=products
    )


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():

    conn = get_connection()
    cursor = conn.cursor()

    # Total Products

    cursor.execute(
        "SELECT COUNT(*) FROM products"
    )

    total_products = cursor.fetchone()[0]

    # Low Stock

    cursor.execute("""
        SELECT COUNT(*)
        FROM products
        WHERE quantity < 10
    """)

    low_stock = cursor.fetchone()[0]

    # Low Stock Products

    cursor.execute("""
        SELECT product_name, quantity
        FROM products
        WHERE quantity < 10
    """)

    low_stock_products = cursor.fetchall()

    
    
    # Expiring Soon Count

    cursor.execute("""
     SELECT COUNT(*)
     FROM products
     WHERE expiry_date >= CURDATE()
        AND expiry_date <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
     """)

    expiring_soon_count = cursor.fetchone()[0]

    # Keep this variable for the existing dashboard template
    expiry_products = expiring_soon_count

    # Available Stock

    cursor.execute(
        "SELECT SUM(quantity) FROM products"
    )

    available_stock = cursor.fetchone()[0]

    if available_stock is None:

        available_stock = 0

    # Today's Sales

    cursor.execute("""
        SELECT IFNULL(SUM(quantity_sold), 0)
        FROM sales
        WHERE sale_date = CURDATE()
    """)

    today_sales = cursor.fetchone()[0]

    # Total Revenue

    cursor.execute("""
        SELECT IFNULL(
            SUM(s.quantity_sold * p.price),
            0
        )
        FROM sales s
        JOIN products p
        ON s.product_id = p.id
    """)

    total_revenue = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    # Machine Learning

    ml_result = predict_demand()

    print(ml_result)

    # AI Recommendation

    try:

        response = client.chat.completions.create(

            model="openai/gpt-oss-20b",

            messages=[

                {
                    "role": "system",
                    "content":
                    "You are an inventory management assistant."
                },

                {
                    "role": "user",
                    "content": f"""
                    Total Products: {total_products}
                    Available Stock: {available_stock}
                    Low Stock Products: {low_stock}
                    Today's Sales: {today_sales}

                    Give a short retail inventory
                    recommendation in 2-3 lines.
                    """
                }

            ],

            temperature=0.3,
            max_tokens=100
        )

        ai_message = (
            response
            .choices[0]
            .message
            .content
            .strip()
        )

    except Exception as e:

        print(
            "Groq AI Error:",
            e
        )

        ai_message = (
            "AI recommendation is temporarily unavailable."
        )

    return render_template(

        "dashboard.html",

        username="Admin",

        total_products=total_products,

        available_stock=available_stock,

        today_sales=today_sales,

        total_revenue=total_revenue,

        low_stock=low_stock,

        low_stock_products=low_stock_products,

        expiry_products=expiry_products,

        expiring_soon_count=expiring_soon_count,
        
        ai_message=ai_message,

        ml_result=ml_result
    )

@app.route('/ai-analysis')
def ai_analysis():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            id,
            product_name,
            quantity,
            expiry_date
        FROM products
        ORDER BY id DESC
    """)

    products = cursor.fetchall()

    total_products = len(products)
    expired_products = 0
    expiring_products = 0
    low_stock = 0

    expiry_analysis = []
    demand_predictions = []
    insights = []
    recommendations = []

    # Random Forest Demand Prediction
    ml_result = predict_demand()

    prediction_map = {}

    if isinstance(ml_result.get("prediction"), list):

       for item in ml_result["prediction"]:

          prediction_map[item["product_id"]] = item["demand"]

    for product in products:

        product_name = product["product_name"]
        quantity = product["quantity"]
        expiry_date = product["expiry_date"]

        # Low Stock
        if quantity is not None and quantity < 10:

            low_stock += 1

            insights.append(
                f"{product_name} has low stock ({quantity} units)."
            )

            recommendations.append(
                f"Consider restocking {product_name}."
            )

        # Expiry Analysis
        days_left, status = analyze_expiry(expiry_date)

        if status == "Expired":

            expired_products += 1

            insights.append(
                f"{product_name} has expired and should be checked immediately."
            )

            recommendations.append(
                f"Remove or check {product_name} because it has expired."
            )

        elif status == "Expiring Soon":

            expiring_products += 1

            insights.append(
                f"{product_name} will expire in {days_left} day(s)."
            )

            recommendations.append(
                f"Prioritize selling or monitoring {product_name} before expiry."
            )

        expiry_analysis.append({
            "product_name": product_name,
            "expiry_date": expiry_date,
            "days_left": days_left,
            "status": status
        })


        # Random Forest Demand Prediction
        predicted_demand = prediction_map.get(product["id"])

        demand_predictions.append({
           "product_name": product_name,
           "current_stock": quantity,
           "predicted_demand": predicted_demand
        })

    cursor.close()
    conn.close()

    current_date = datetime.now().strftime("%d %b %Y")

    return render_template(
        "ai_analysis.html",

        total_products=total_products,

        expired_products=expired_products,

        expiring_products=expiring_products,

        low_stock=low_stock,

        expiry_analysis=expiry_analysis,

        demand_predictions=demand_predictions,

        insights=insights,

        recommendations=recommendations,

        current_date=current_date
    )

# =========================================================
# REPORTS
# =========================================================

@app.route("/reports")
def reports():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Total Products
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM products
    """)
    total_products = cursor.fetchone()["total"]

    # Expired Products
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM products
        WHERE expiry_date < CURDATE()
    """)
    expired_products = cursor.fetchone()["total"]

    # Expiring Soon
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM products
        WHERE expiry_date >= CURDATE()
        AND expiry_date <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
    """)
    expiring_products = cursor.fetchone()["total"]

    # Safe Products

    cursor.execute("""
      SELECT COUNT(*) AS total
      FROM products
      WHERE expiry_date > DATE_ADD(CURDATE(), INTERVAL 30 DAY)
      AND quantity >= 10
    """)

    safe_products = cursor.fetchone()["total"]

    # Low Stock
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM products
        WHERE quantity < 10
    """)
    low_stock = cursor.fetchone()["total"]

    # Total Stock
    cursor.execute("""
        SELECT IFNULL(SUM(quantity), 0) AS total
        FROM products
    """)
    total_stock = cursor.fetchone()["total"]

    # Total Revenue
    cursor.execute("""
        SELECT IFNULL(
            SUM(s.quantity_sold * p.price),
            0
        ) AS total
        FROM sales s
        JOIN products p
        ON s.product_id = p.id
    """)
    total_revenue = cursor.fetchone()["total"]

    # Product Report
    cursor.execute("""
        SELECT
            id,
            product_name,
            quantity,
            price,
            manufacturing_date,
            expiry_date,
            supplier,
            net_weight
        FROM products
        ORDER BY id DESC
    """)

    products = cursor.fetchall()

    cursor.close()
    conn.close()

    current_date = datetime.now().strftime("%d %b %Y")

    return render_template(
        "reports.html",
        total_products=total_products,
        expired_products=expired_products,
        expiring_products=expiring_products,
        low_stock=low_stock,
        safe_products=safe_products,
        total_stock=total_stock,
        total_revenue=total_revenue,
        products=products,
        current_date=current_date
    )

@app.route("/alerts")
def alerts():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Expired Products
    cursor.execute("""
        SELECT
            id,
            product_name,
            quantity,
            expiry_date,
            supplier,
            net_weight
        FROM products
        WHERE expiry_date < CURDATE()
        ORDER BY expiry_date ASC
    """)

    expired_products = cursor.fetchall()


    # Expiring Soon Products
    cursor.execute("""
        SELECT
            id,
            product_name,
            quantity,
            expiry_date,
            supplier,
            net_weight
        FROM products
        WHERE expiry_date >= CURDATE()
        AND expiry_date <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
        ORDER BY expiry_date ASC
    """)

    expiring_products = cursor.fetchall()


    # Low Stock Products
    cursor.execute("""
        SELECT
            id,
            product_name,
            quantity,
            expiry_date,
            supplier,
            net_weight
        FROM products
        WHERE quantity < 10
        ORDER BY quantity ASC
    """)

    low_stock_products = cursor.fetchall()


    cursor.close()
    conn.close()


    # Total Alerts
    total_alerts = (
        len(expired_products)
        + len(expiring_products)
        + len(low_stock_products)
    )


    current_date = datetime.now().strftime("%d %b %Y")


    return render_template(
        "alerts.html",

        expired_products=expired_products,

        expiring_products=expiring_products,

        low_stock_products=low_stock_products,

        total_alerts=total_alerts,

        current_date=current_date
    )

@app.route("/expiry-detection")
def expiry_detection():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            id,
            product_name,
            quantity,
            price,
            manufacturing_date,
            expiry_date,
            supplier,
            net_weight
        FROM products
        ORDER BY expiry_date ASC
    """)

    products = cursor.fetchall()

    cursor.close()
    conn.close()

    today = datetime.now().date()

    expired_products = []
    expiring_products = []
    safe_products = []

    for product in products:

        expiry_date = product["expiry_date"]

        # MySQL datetime -> date
        if hasattr(expiry_date, "date"):
            expiry_date = expiry_date.date()

        # Expired
        if expiry_date < today:

            product["status"] = "Expired"

            product["days_left"] = (today - expiry_date).days

            expired_products.append(product)

        else:

            days_left = (expiry_date - today).days

            product["days_left"] = days_left

            # Expiring within 30 days
            if days_left <= 30:

                product["status"] = "Expiring Soon"

                expiring_products.append(product)

            # Safe
            else:

                product["status"] = "Safe"

                safe_products.append(product)

    # Find nearest expiry
    nearest_product = None

    if expiring_products:

        nearest_product = expiring_products[0]

    elif safe_products:

        nearest_product = safe_products[0]

    current_date = today.strftime("%d %b %Y")

    return render_template(
        "expiry_detection.html",
        expired_products=expired_products,
        expiring_products=expiring_products,
        safe_products=safe_products,
        nearest_product=nearest_product,
        total_products=len(products),
        current_date=current_date
    )

# =========================================================
# SCAN PAGE
# =========================================================

@app.route("/scan")
def scan():

    return render_template("scan.html")


# =========================================================
# QR CODE IMAGE DETECTION
# =========================================================

@app.route("/detect-qr", methods=["POST"])
def detect_qr():

    try:

        # Check uploaded image
        if "image" not in request.files:
            return jsonify({
                "success": False,
                "message": "No image uploaded"
            }), 400

        file = request.files["image"]

        if file.filename == "":
            return jsonify({
                "success": False,
                "message": "No image selected"
            }), 400

        # Read image
        image_bytes = file.read()

        np_array = np.frombuffer(
            image_bytes,
            np.uint8
        )

        image = cv2.imdecode(
            np_array,
            cv2.IMREAD_COLOR
        )

        if image is None:
            return jsonify({
                "success": False,
                "message": "Invalid image"
            }), 400

        print("QR image received:", image.shape)

        # QR detector
        detector = cv2.QRCodeDetector()

        # -------------------------------------------------
        # Function to try detection
        # -------------------------------------------------

        def detect(img):

            try:

                data, points, _ = detector.detectAndDecode(img)

                if data:
                    print("QR FOUND:", data)
                    return data

            except Exception as e:

                print("Detection error:", e)

            return None

        # -------------------------------------------------
        # 1. Original image
        # -------------------------------------------------

        result = detect(image)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        # -------------------------------------------------
        # 2. Resize
        # -------------------------------------------------

        enlarged = cv2.resize(
            image,
            None,
            fx=3,
            fy=3,
            interpolation=cv2.INTER_CUBIC
        )

        result = detect(enlarged)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        # -------------------------------------------------
        # 3. Grayscale
        # -------------------------------------------------

        gray = cv2.cvtColor(
            enlarged,
            cv2.COLOR_BGR2GRAY
        )

        result = detect(gray)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        # -------------------------------------------------
        # 4. Sharpen
        # -------------------------------------------------

        kernel = np.array([
            [0, -1, 0],
            [-1, 5, -1],
            [0, -1, 0]
        ])

        sharpened = cv2.filter2D(
            gray,
            -1,
            kernel
        )

        result = detect(sharpened)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        # -------------------------------------------------
        # 5. Contrast enhancement
        # -------------------------------------------------

        clahe = cv2.createCLAHE(
            clipLimit=3.0,
            tileGridSize=(8, 8)
        )

        enhanced = clahe.apply(gray)

        result = detect(enhanced)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        # -------------------------------------------------
        # 6. OTSU threshold
        # -------------------------------------------------

        _, threshold = cv2.threshold(
            enhanced,
            0,
            255,
            cv2.THRESH_BINARY +
            cv2.THRESH_OTSU
        )

        result = detect(threshold)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        # -------------------------------------------------
        # 7. Adaptive threshold
        # -------------------------------------------------

        adaptive = cv2.adaptiveThreshold(
            enhanced,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            7
        )

        result = detect(adaptive)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        # -------------------------------------------------
        # 8. Rotation
        # -------------------------------------------------

        rotated_90 = cv2.rotate(
            enlarged,
            cv2.ROTATE_90_CLOCKWISE
        )

        result = detect(rotated_90)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        rotated_180 = cv2.rotate(
            enlarged,
            cv2.ROTATE_180
        )

        result = detect(rotated_180)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        rotated_270 = cv2.rotate(
            enlarged,
            cv2.ROTATE_90_COUNTERCLOCKWISE
        )

        result = detect(rotated_270)

        if result:
            return jsonify({
                "success": True,
                "qr_data": result
            })

        # -------------------------------------------------
        # QR NOT FOUND
        # -------------------------------------------------

        print("QR NOT DETECTED")

        return jsonify({
            "success": False,
            "message": "QR code could not be detected"
        })

    except Exception as e:

        print("QR Detection Error:", e)

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# =========================================================
# SALES CHART DATA
# =========================================================

@app.route("/sales_chart_data")
def sales_chart_data():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            sale_date,
            SUM(quantity_sold)
        FROM sales
        GROUP BY sale_date
        ORDER BY sale_date
    """)

    data = cursor.fetchall()

    cursor.close()
    conn.close()

    labels = []
    values = []

    for row in data:

        labels.append(str(row[0]))
        values.append(row[1])

    return jsonify({
        "labels": labels,
        "values": values
    })


# =========================================================
# MONTHLY SALES
# =========================================================

@app.route("/monthly_sales_data")
def monthly_sales_data():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            MONTH(sale_date) AS month,
            SUM(quantity_sold) AS total_sales
        FROM sales
        GROUP BY MONTH(sale_date)
    """)

    result = cursor.fetchall()

    cursor.close()
    conn.close()

    sales_data = {
        1: 0,
        2: 0,
        3: 0,
        4: 0,
        5: 0,
        6: 0,
        7: 0,
        8: 0,
        9: 0,
        10: 0,
        11: 0,
        12: 0
    }

    for month, total in result:

        sales_data[month] = total

    labels = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec"
    ]

    values = [
        sales_data[1],
        sales_data[2],
        sales_data[3],
        sales_data[4],
        sales_data[5],
        sales_data[6],
        sales_data[7],
        sales_data[8],
        sales_data[9],
        sales_data[10],
        sales_data[11],
        sales_data[12]
    ]

    return jsonify({
        "labels": labels,
        "values": values
    })


# =========================================================
# SALES
# =========================================================

@app.route("/sales", methods=["GET", "POST"])
def sales():

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        product_id = request.form["product_id"]

        quantity_sold = request.form["quantity_sold"]

        sale_date = request.form["sale_date"]

        cursor.execute("""
            INSERT INTO sales
            (
                product_id,
                quantity_sold,
                sale_date
            )
            VALUES (%s, %s, %s)
        """, (
            product_id,
            quantity_sold,
            sale_date
        ))

        cursor.execute("""
            UPDATE products
            SET quantity = quantity - %s
            WHERE id = %s
        """, (
            quantity_sold,
            product_id
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/sales")

    # Sales history

    cursor.execute("""
        SELECT
            id,
            product_id,
            quantity_sold,
            sale_date
        FROM sales
        ORDER BY sale_date DESC
    """)

    sales_data = cursor.fetchall()

    # Products

    cursor.execute("""
        SELECT *
        FROM products
    """)

    products = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "sales.html",
        sales_data=sales_data,
        products=products
    )


# =========================================================
# SUPPLIERS
# =========================================================

@app.route("/suppliers", methods=["GET", "POST"])
def suppliers():

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        supplier_name = request.form["supplier_name"]

        contact = request.form["contact"]

        email = request.form["email"]

        cursor.execute("""
            INSERT INTO suppliers
            (
                supplier_name,
                contact,
                email
            )
            VALUES (%s, %s, %s)
        """, (
            supplier_name,
            contact,
            email
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/suppliers")

    cursor.execute("""
        SELECT *
        FROM suppliers
    """)

    suppliers = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "suppliers.html",
        suppliers=suppliers
    )


# =========================================================
# DELETE SUPPLIER
# =========================================================

@app.route("/delete_supplier/<int:id>")
def delete_supplier(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM suppliers
        WHERE id=%s
        """,
        (id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/suppliers")


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    return redirect("/login")


# =========================================================
# AI TEST
# =========================================================

@app.route("/ai-test")
def ai_test():

    try:

        response = client.chat.completions.create(

            model="openai/gpt-oss-20b",

            messages=[

                {
                    "role": "user",
                    "content":
                    "Give a short inventory management suggestion"
                }

            ],

            temperature=0.3,
            max_tokens=100
        )

        ai_reply = (
            response
            .choices[0]
            .message
            .content
            .strip()
        )

        return ai_reply

    except Exception as e:

        print(
            "Groq AI Error:",
            e
        )

        return "AI service is temporarily unavailable."


# =========================================================
# DATABASE TEST
# =========================================================

@app.route("/db-test")
def db_test():

    try:

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute(
            "SELECT DATABASE();"
        )

        db = cursor.fetchone()

        cursor.close()
        conn.close()

        return (
            "Connected Successfully to Database: "
            + str(db[0])
        )

    except Exception as e:

        return (
            "Database Connection Error: "
            + str(e)
        )


# =========================================================
# PRODUCT DETAILS
# =========================================================

@app.route("/product/<int:id>")
def product_details(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            product_name,
            category,
            quantity,
            price,
            expiry_date,
            supplier,
            manufacturing_date,
            ingredients,
            qr_code,
            net_weight
        FROM products
        WHERE id=%s
    """, (
        id,
    ))

    product = cursor.fetchone()

    status = ""
    days_left = 0

    if product:

        expiry_date = product[5]

        today = datetime.today().date()

        if isinstance(
            expiry_date,
            str
        ):

            expiry_date = datetime.strptime(
                expiry_date,
                "%Y-%m-%d"
            ).date()

        days_left = (
            expiry_date - today
        ).days

        if days_left < 0:

            status = "Expired"

        elif days_left <= 30:

            status = "Expiring Soon"

        else:

            status = "Safe"

    cursor.close()
    conn.close()

    return render_template(

        "product_details.html",

        product=product,

        status=status,

        days_left=days_left
    )

@app.route("/delete_product/<int:id>", methods=["POST"])
def delete_product(id):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        # Get QR path before deleting product
        cursor.execute("""
            SELECT qr_code
            FROM products
            WHERE id=%s
        """, (id,))

        product = cursor.fetchone()

        # Delete product from database
        cursor.execute("""
            DELETE FROM products
            WHERE id=%s
        """, (id,))

        conn.commit()

        # Delete QR image file if it exists
        if product and product[0]:

            qr_path = product[0]

            if os.path.exists(qr_path):
                os.remove(qr_path)

        return redirect("/products")

    except Exception as e:

        conn.rollback()

        print("Delete Product Error:", e)

        return "Error while deleting product: " + str(e)

    finally:

        cursor.close()
        conn.close()



# =========================================================
# FLEXIBLE PRODUCT DATE DETECTION
# =========================================================

MONTH_NAMES = (
    r"(?:JAN(?:UARY)?|FEB(?:RUARY)?|MAR(?:CH)?|"
    r"APR(?:IL)?|MAY|JUN(?:E)?|JUL(?:Y)?|"
    r"AUG(?:UST)?|SEP(?:TEMBER)?|OCT(?:OBER)?|"
    r"NOV(?:EMBER)?|DEC(?:EMBER)?)"
)


DATE_PATTERN = re.compile(
    r"(?<!\d)(?:"
    r"\d{4}[-/.]\d{1,2}[-/.]\d{1,2}"
    r"|"
    r"\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}"
    r"|"
    r"\d{1,2}(?:ST|ND|RD|TH)?\s+"
    + MONTH_NAMES + r"\.?,?\s*\d{2,4}"
    r"|"
    + MONTH_NAMES + r"\.?\s+\d{1,2}(?:ST|ND|RD|TH)?,?\s+\d{2,4}"
    r"|"
    + MONTH_NAMES + r"\.?\s+\d{4}"
    r"|"
    + MONTH_NAMES + r"\.?\s*\d{2}"
    r"|"
    r"\d{1,2}[/-]\d{4}"
    r")(?!\d)",
    re.IGNORECASE
)




def parse_detected_date(date_text):
    value = date_text.strip().upper()
    value = re.sub(r"(\d)(ST|ND|RD|TH)\b", r"\1", value)
    value = re.sub(r"\s+", " ", value)
    value = value.replace(",", " ").strip()

    formats = [
        "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y",
        "%d/%m/%y", "%d-%m-%y", "%d.%m.%y",
        "%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d",
        "%d %b %Y", "%d %B %Y",
        "%d %b %y", "%d %B %y",
        "%b %d %Y", "%B %d %Y",
        "%b %d %y", "%B %d %y",
        "%b %Y", "%B %Y",
        "%m/%Y", "%m-%Y"
    ]

    for fmt in formats:
        try:
            parsed = datetime.strptime(value.title(), fmt)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue

    return None



# =========================================================
# NORMALIZE OCR TEXT
# =========================================================

def normalize_ocr_text(text):
    if not text:
        return ""

    text = text.upper()

    # Common OCR mistakes correction
    replacements = {
        "MANUF ACTURED": "MANUFACTURED",
        "MANUF ACTURING": "MANUFACTURING",
        "EXP IRY": "EXPIRY",
        "M.F.D": "MFD",
        "M.F.G": "MFG",
        "E.X.P": "EXP",
        "USE-BY": "USE BY",
        "BEST-BEFORE": "BEST BEFORE",
        "QUANTlTY": "QUANTITY",
        "QUANT1TY": "QUANTITY",
        "NET WE1GHT": "NET WEIGHT",
        "NET WElGHT": "NET WEIGHT",
    }

    for wrong, correct in replacements.items():
        text = text.replace(wrong, correct)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text



# =========================================================
# OCR - PRODUCT LABEL DETECTION
# =========================================================

@app.route("/ocr", methods=["GET", "POST"])
def ocr():
    product_id = request.args.get("product_id")

    if request.method == "POST":
        uploaded_file = request.files.get("image")
        if not uploaded_file or not uploaded_file.filename:
            return "Please select a product image."

        upload_folder = os.path.join("static", "uploads")
        os.makedirs(upload_folder, exist_ok=True)

        # Unique filename use panna race condition thadukkalaam
        ext = os.path.splitext(uploaded_file.filename)[1] or ".jpg"
        unique_filename = f"{uuid.uuid4().hex}{ext}"
        image_path = os.path.join(upload_folder, unique_filename)
        uploaded_file.save(image_path)

        # 2. Image Reading & Scaling
        original_image = cv2.imread(image_path)
        if original_image is None:
            return "Unable to read image. Please upload a valid JPG or PNG."

        h, w = original_image.shape[:2]
        max_dim = max(h, w)
        if max_dim < 1500 or max_dim > 2500:
            scale = 1800 / max_dim
            original_image = cv2.resize(
                original_image, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC
            )

        gray = cv2.cvtColor(original_image, cv2.COLOR_BGR2GRAY)
        enhanced = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)

        # 3. Single Efficient OCR Pass
        ocr_results = READER.readtext(enhanced, detail=1, paragraph=False)

        # Parse detected items with bounding box metrics
        parsed_items = []
        for bbox, text, conf in ocr_results:
            cleaned = text.strip()
            if not cleaned or conf < 0.25:
                continue
            
            # Box height calculate seivom (font size kandupikka)
            box_height = abs(bbox[2][1] - bbox[0][1])
            y_center = (bbox[0][1] + bbox[2][1]) / 2
            parsed_items.append({
                "text": cleaned,
                "confidence": conf,
                "height": box_height,
                "y": y_center,
                "bbox": bbox
            })

        full_raw_text = " ".join([item["text"] for item in parsed_items])
        clean_text = normalize_ocr_text(full_raw_text)

        # 4. Product Name Extraction (Heuristic: Largest font / header text)
        product_name = None
        ignored_names = {
            "MFD", "MFG", "PKD", "EXP", "EXPIRY", "BATCH", "MRP", "PRICE", 
            "NET WT", "NET WEIGHT", "INGREDIENTS", "NUTRITION", "USE BY"
        }
        
        # Sort by font height (periya text dhaan brand/product name)
        sorted_by_size = sorted(parsed_items, key=lambda x: x["height"], reverse=True)
        for item in sorted_by_size:
            txt = item["text"].strip()
            upper_txt = txt.upper()
            if len(txt) >= 3 and not any(ign in upper_txt for ign in ignored_names):
                if not re.search(r"\b\d{1,2}[/-]\d{2,4}\b", txt) and re.search(r"[A-Za-z]", txt):
                    product_name = txt
                    break

        
        print("========== OCR DEBUG ==========")
        print("OCR TEXT:", clean_text)
        print("EXP DATE MATCH:", re.findall(
        r"\b(?:EXP|EXPIRY|EXPIRATION|USE\s*BY|BEST\s*BEFORE)\b",
        clean_text,
        re.IGNORECASE
        ))
        print("DATE MATCH:", DATE_PATTERN.findall(clean_text))
        
        
        # 5. FLEXIBLE MFD / PKT / EXP DATE DETECTION

        mfd, mfd_db = None, None
        exp, exp_db = None, None

        ordered_items = sorted(
            parsed_items,
            key=lambda item: (item["y"], item["bbox"][0][0])
        )

        clean_text = normalize_ocr_text(
            " ".join(item["text"] for item in ordered_items)
        )

        # Common OCR label corrections
        clean_text = re.sub(r"\bEX[P7]\s*\.?\s*DATE\b", "EXP DATE", clean_text)
        clean_text = re.sub(r"\bEXPIRY\s*\.?\s*DATE\b", "EXPIRY DATE", clean_text)
        clean_text = re.sub(r"\bMFG\s*\.?\s*DATE\b", "MFG DATE", clean_text)
        clean_text = re.sub(r"\bMFD\s*\.?\s*DATE\b", "MFD DATE", clean_text)
        clean_text = re.sub(r"\bUSE\s*BY\b", "USE BY", clean_text)
        clean_text = re.sub(r"\bBEST\s*BEFORE\b", "BEST BEFORE", clean_text)

        label_patterns = [
            (
                "mfd",
                r"\b(?:MFD|MFG|PKD|PKT|PACKED|MANUFACTURED|MANUFACTURING)"
                r"\.?\s*(?:DATE)?\b"
            ),
            (
                "exp",
                r"\b(?:EXP|EXPIRY|EXPIRES|EXPIRATION|USE\s*BY|"
                r"BEST\s*BEFORE|BBE|VALID\s*UNTIL|VALID\s*THRU)"
                r"\.?\s*(?:DATE|ON)?\b"
            )
        ]

        # Label-kku pakkathula irukkura date-ai kandupidikkavum
        for label_type, label_pattern in label_patterns:
            for label_match in re.finditer(
                label_pattern, clean_text, re.IGNORECASE
            ):
                start = label_match.end()
                nearby_text = clean_text[start:start + 100]

                next_label = re.search(
                    r"\b(?:MFD|MFG|PKD|PKT|EXP|EXPIRY|EXPIRES|"
                    r"EXPIRATION|USE\s*BY|BEST\s*BEFORE|BBE)\b",
                    nearby_text,
                    re.IGNORECASE
                )

                if next_label:
                    nearby_text = nearby_text[:next_label.start()]

                for match in DATE_PATTERN.finditer(nearby_text):
                    raw_date = match.group(0).strip()
                    parsed_date = parse_detected_date(raw_date)

                    if not parsed_date:
                        continue

                    if label_type == "mfd" and mfd_db is None:
                        mfd = raw_date
                        mfd_db = parsed_date
                        break

                    if label_type == "exp" and exp_db is None:
                        exp = raw_date
                        exp_db = parsed_date
                        break

        # All detected dates-ai collect pannuvom
        distinct_dates = []
        seen_dates = set()

        for match in DATE_PATTERN.finditer(clean_text):
            raw_date = match.group(0).strip()
            parsed_date = parse_detected_date(raw_date)

            if parsed_date and parsed_date not in seen_dates:
                seen_dates.add(parsed_date)
                distinct_dates.append({
                    "text": raw_date,
                    "value": parsed_date
                })

        # Label OCR-la miss aana, rendu dates irundha fallback
        if len(distinct_dates) == 2:
            if mfd_db is None and exp_db is None:
                mfd, mfd_db = distinct_dates[0]["text"], distinct_dates[0]["value"]
                exp, exp_db = distinct_dates[1]["text"], distinct_dates[1]["value"]
            elif exp_db is None and mfd_db is not None:
                for item in distinct_dates:
                    if item["value"] != mfd_db:
                        exp, exp_db = item["text"], item["value"]
                        break
            elif mfd_db is None and exp_db is not None:
                for item in distinct_dates:
                    if item["value"] != exp_db:
                        mfd, mfd_db = item["text"], item["value"]
                        break

        print("========== OCR DATE DEBUG ==========")
        print("OCR TEXT:", clean_text)
        print("DETECTED DATES:", distinct_dates)
        print("MFD:", mfd, mfd_db)
        print("EXP:", exp, exp_db)

        # Manufacturing date expiry date-kku appuram irundha reject pannuvom
        if mfd_db and exp_db and mfd_db > exp_db:
            print("WARNING: MFD is after EXP. Please verify the dates.")
            mfd = mfd_db = None
            exp = exp_db = None

        # BEST BEFORE duration
        if not exp:
            bb_match = re.search(
                BEST_BEFORE_PATTERN, clean_text, re.IGNORECASE
            )
            if bb_match and mfd_db:
                exp = f"{bb_match.group(1)} {bb_match.group(2)} from MFD"


        # 6. MRP / Price Detection
        price = None
        price_match = re.search(
            r"(?:MRP|M\.R\.P\.?|PRICE|RS\.?|₹)\s*[:.\-]?\s*(?:RS\.?|₹)?\s*(\d+(?:\.\d{1,2})?)\s*(?:/-)?",
            clean_text,
            re.IGNORECASE
        )
        if price_match:
            price = price_match.group(1)

        # 7. Net Weight & Quantity
        net_weight = None
        weight_match = re.search(
            r"\b(?:NET\s*(?:WT|WEIGHT|CONTENT)?\.?\s*[:\-]?\s*)?(\d+(?:\.\d+)?)\s*(KG|G|GM|GMS|MG|ML|L|LTR)\b",
            clean_text,
            re.IGNORECASE
        )
        if weight_match:
            net_weight = f"{weight_match.group(1)} {weight_match.group(2).lower()}"

        quantity = None
        qty_match = re.search(
            r"\b(?:QTY|QUANTITY|PACK\s+OF)\s*[:\-]?\s*(\d+)",
            clean_text,
            re.IGNORECASE
        )
        if qty_match:
            quantity = qty_match.group(1)

        # 8. Database Insert (Including Price & Quantity)
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO pending_products
                (
                    product_id, product_name, manufacturing_date,
                    expiry_date, price, quantity, net_weight, status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'Pending')
                """,
                (
                    int(product_id) if product_id and product_id.isdigit() else None,
                    product_name,
                    mfd_db,
                    exp_db,
                    price,
                    quantity,
                    net_weight
                )
            )
            conn.commit()
            pending_id = cursor.lastrowid
        except Exception:
            if conn:
                conn.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        return render_template(
            "ocr_result.html",
            product_id=product_id,
            pending_id=pending_id,
            product_name=product_name,
            mfd=mfd,
            exp=exp,
            mfd_db=mfd_db,
            exp_db=exp_db,
            price=price,
            quantity=quantity,
            net_weight=net_weight
        )

    return render_template("ocr.html", product_id=product_id)



# =========================================================
# APPROVE PRODUCT
#
# STEP 1:
# QR EXISTS + DETAILS
# -> UPDATE EXISTING PRODUCT
# -> NO NEW QR
#
# STEP 2:
# QR DOES NOT EXIST + DETAILS
# -> SAVE/UPDATE PRODUCT
# -> NO QR GENERATION
# =========================================================

@app.route(
    "/approve_product/<int:pending_id>",
    methods=["POST"]
)
def approve_product(pending_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        # -----------------------------------------
        # GET PENDING PRODUCT
        # -----------------------------------------

        cursor.execute("""
            SELECT
                product_name,
                manufacturing_date,
                expiry_date,
                net_weight
            FROM pending_products
            WHERE id=%s
        """, (
            pending_id,
        ))

        pending = cursor.fetchone()

        if not pending:

            return "Pending product not found"

        pending_product_name = pending[0]

        pending_mfd = pending[1]

        pending_exp = pending[2]

        pending_net_weight = pending[3]

        # -----------------------------------------
        # EXISTING PRODUCT ID
        # -----------------------------------------

        product_id = request.form.get(
            "product_id"
        )

        # -----------------------------------------
        # ADMIN VERIFIED DETAILS
        # -----------------------------------------

        product_name = request.form.get(
            "product_name",
            ""
        ).strip()

        if not product_name:

            product_name = pending_product_name

        price = request.form.get(
            "price",
            "0"
        )

        quantity = request.form.get(
            "quantity",
            "0"
        )

        # -----------------------------------------
        # GET MFD AND EXP DATES
        # -----------------------------------------

        mfd_input = request.form.get(
            "manufacturing_date", ""
        ).strip()

        exp_input = request.form.get(
            "expiry_date", ""
        ).strip()

        # First convert the form values
        manufacturing_date = convert_to_mysql_date(mfd_input)
        expiry_date = convert_to_mysql_date(exp_input)

        # If form date is empty OR invalid,
        # use the date stored in pending_products
        if not manufacturing_date and pending_mfd:
            manufacturing_date = convert_to_mysql_date(
                str(pending_mfd)
            )

        if not expiry_date and pending_exp:
            expiry_date = convert_to_mysql_date(
                str(pending_exp)
            )

        # Debug output
        print("========== APPROVE DATE DEBUG ==========")
        print("FORM MFD:", repr(mfd_input))
        print("FORM EXP:", repr(exp_input))
        print("PENDING MFD:", repr(pending_mfd))
        print("PENDING EXP:", repr(pending_exp))
        print("FINAL MFD:", repr(manufacturing_date))
        print("FINAL EXP:", repr(expiry_date))
        print("========================================")

        net_weight = request.form.get(
            "net_weight",
            ""
        ).strip()

        if not net_weight:

            net_weight = pending_net_weight

        # =================================================
        # STEP 1
        # EXISTING QR / EXISTING PRODUCT
        # =================================================

        if product_id:

            cursor.execute("""
                UPDATE products
                SET
                    product_name=%s,
                    quantity=%s,
                    price=%s,
                    manufacturing_date=%s,
                    expiry_date=%s,
                    net_weight=%s
                WHERE id=%s
            """, (
                product_name,
                quantity,
                price,
                manufacturing_date,
                expiry_date,
                net_weight,
                product_id
            ))

            saved_product_id = product_id

        # =================================================
        # STEP 2
        # NO QR + PRODUCT DETAILS AVAILABLE
        #
        # IMPORTANT:
        # QR GENERATE PANNAVE KUDATHU
        # =================================================

        else:

            cursor.execute("""
                SELECT id
                FROM products
                WHERE product_name=%s
                LIMIT 1
            """, (
                product_name,
            ))

            existing_product = cursor.fetchone()

            # -----------------------------------------
            # EXISTING PRODUCT NAME
            # -----------------------------------------

            if existing_product:

                saved_product_id = existing_product[0]

                cursor.execute("""
                    UPDATE products
                    SET
                        quantity=%s,
                        price=%s,
                        manufacturing_date=%s,
                        expiry_date=%s,
                        net_weight=%s
                    WHERE id=%s
                """, (
                    quantity,
                    price,
                    manufacturing_date,
                    expiry_date,
                    net_weight,
                    saved_product_id
                ))

            # -----------------------------------------
            # COMPLETELY NEW PRODUCT
            # WITHOUT QR
            # -----------------------------------------

            else:

                cursor.execute("""
                    INSERT INTO products
                    (
                        product_name,
                        quantity,
                        price,
                        expiry_date,
                        supplier,
                        manufacturing_date,
                        net_weight
                    )
                    VALUES
                    (
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        %s
                    )
                """, (
                    product_name,
                    quantity,
                    price,
                    expiry_date,
                    "Unknown",
                    manufacturing_date,
                    net_weight
                ))

                saved_product_id = cursor.lastrowid

                # -------------------------------------
                # NO QR GENERATION HERE
                # -------------------------------------
                #
                # products.qr_code will remain NULL
                #
                # -------------------------------------

        # -----------------------------------------
        # MARK PENDING AS APPROVED
        # -----------------------------------------

        cursor.execute("""
            UPDATE pending_products
            SET
                status='Approved',
                product_id=%s
            WHERE id=%s
        """, (
            saved_product_id,
            pending_id
        ))

        conn.commit()

        return redirect("/products")

    except Exception as e:

        conn.rollback()

        print(
            "Approve Product Error:",
            e
        )

        return (
            "Error while approving product: "
            + str(e)
        )

    finally:

        cursor.close()
        conn.close()


# =========================================================
# STEP 3
# MANUAL PRODUCT ENTRY
#
# QR ILLA + DETAILS ILLA
# -> ADMIN ENTER DETAILS
# -> SAVE
# -> GENERATE QR
# =========================================================

@app.route("/add_product", methods=["GET", "POST"])
def add_product():

    if request.method == "POST":

        product_name = request.form.get(
            "product_name", ""
        ).strip()

        category = request.form.get(
            "category", ""
        ).strip()

        quantity = request.form.get(
            "quantity", "0"
        )

        price = request.form.get(
            "price", "0"
        )

        manufacturing_date = convert_to_mysql_date(
            request.form.get("manufacturing_date")
        )

        expiry_date = convert_to_mysql_date(
            request.form.get("expiry_date")
        )

        supplier = request.form.get(
            "supplier", "Unknown"
        ).strip()

        ingredients = request.form.get(
            "ingredients", ""
        ).strip()

        net_weight = request.form.get(
            "net_weight", ""
        ).strip()

        if not product_name:
            return "Product name is required"

        conn = get_connection()
        cursor = conn.cursor()

        try:

            # -----------------------------------------
            # SAVE PRODUCT
            # -----------------------------------------

            cursor.execute("""
                INSERT INTO products
                (
                    product_name,
                    category,
                    quantity,
                    price,
                    expiry_date,
                    supplier,
                    manufacturing_date,
                    ingredients,
                    net_weight
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                )
            """, (
                product_name,
                category,
                quantity,
                price,
                expiry_date,
                supplier,
                manufacturing_date,
                ingredients,
                net_weight
            ))

            saved_product_id = cursor.lastrowid

            # -----------------------------------------
            # GENERATE QR CODE
            # -----------------------------------------

            qr_data = (
                f"http://127.0.0.1:5000/"
                f"product/{saved_product_id}"
            )

            qr = qrcode.make(qr_data)

            qr_folder = "static/images/qr"

            os.makedirs(
                qr_folder,
                exist_ok=True
            )

            qr_path = (
                f"{qr_folder}/"
                f"product_{saved_product_id}.png"
            )

            qr.save(qr_path)

            # -----------------------------------------
            # SAVE QR PATH IN DATABASE
            # -----------------------------------------

            cursor.execute("""
                UPDATE products
                SET qr_code=%s
                WHERE id=%s
            """, (
                qr_path,
                saved_product_id
            ))

            conn.commit()

            return redirect("/products")

        except Exception as e:

            conn.rollback()

            print(
                "Manual Product Error:",
                e
            )

            return (
                "Error while saving product: "
                + str(e)
            )

        finally:

            cursor.close()
            conn.close()

    return render_template(
        "add_product.html"
    )

# =========================================================
# MODELS
# =========================================================

@app.route("/models")
def models():

    models = client.models.list()

    model_list = []

    for model in models.data:

        model_list.append(
            model.id
        )

    return jsonify(
        model_list
    )


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )