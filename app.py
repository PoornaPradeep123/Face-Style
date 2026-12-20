import csv
import hashlib
import hmac
import os
import secrets
import time
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from flask_login import (
    LoginManager,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_mail import Mail, Message
from sqlalchemy import inspect, text
from werkzeug.security import generate_password_hash

from database import Product, User, db
from face_detection import FaceDetection

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "development-only-change-this-secret"
)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///products.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USE_SSL"] = False
app.config["MAIL_USERNAME"] = os.environ.get("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.environ.get("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = os.environ.get("MAIL_USERNAME")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    False  # Local HTTP only; enable for HTTPS deployment.
)

db.init_app(app)
mail = Mail(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to access this page."


@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None


def update_database():
    """Add new columns to existing SQLite tables without deleting existing data."""
    inspector = inspect(db.engine)

    with db.engine.begin() as connection:
        if inspector.has_table("users"):
            user_columns = {column["name"] for column in inspector.get_columns("users")}
            new_user_columns = {
                "phone_number": "VARCHAR(20)",
                "face_shape": "VARCHAR(30)",
                "age_group": "VARCHAR(20)",
                "audience": "VARCHAR(20)",
            }
            for column_name, column_type in new_user_columns.items():
                if column_name not in user_columns:
                    connection.execute(
                        text(
                            f"ALTER TABLE users ADD COLUMN {column_name} {column_type}"
                        )
                    )
                    print(f"Added users.{column_name} column.")

            connection.execute(
                text(
                    "CREATE UNIQUE INDEX IF NOT EXISTS "
                    "uq_users_phone_number ON users (phone_number)"
                )
            )

        if inspector.has_table("products"):
            product_columns = {
                column["name"] for column in inspector.get_columns("products")
            }
            new_product_columns = {
                "audience": "VARCHAR(30) DEFAULT 'unisex'",
                "age_groups": "VARCHAR(200) DEFAULT 'all'",
                "sizes": "VARCHAR(200) DEFAULT 'all'",
                "occasion": "VARCHAR(200) DEFAULT 'casual'",
                "merchant": "VARCHAR(50)",
                "product_url": "TEXT",
                "image_url": "TEXT",
                "availability": "VARCHAR(30) DEFAULT 'unknown'",
            }
            for column_name, column_type in new_product_columns.items():
                if column_name not in product_columns:
                    connection.execute(
                        text(
                            f"ALTER TABLE products ADD COLUMN {column_name} {column_type}"
                        )
                    )
                    print(f"Added products.{column_name} column.")

    print("Database update completed.")


def load_products():
    """Load dataset/products.csv once, if the products table is empty."""
    if Product.query.first():
        print("Product catalogue already exists.")
        return

    dataset_path = Path(__file__).resolve().parent / "dataset" / "products.csv"
    if not dataset_path.exists():
        print("Products CSV file was not found.")
        return

    with dataset_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            print("Products CSV file is empty.")
            return

        reader.fieldnames = [field.strip().lower() for field in reader.fieldnames]
        required_columns = {
            "name",
            "category",
            "audience",
            "age_groups",
            "brand",
            "description",
            "tags",
            "face_shapes",
            "sizes",
            "occasion",
            "price",
        }
        missing_columns = required_columns - set(reader.fieldnames)
        if missing_columns:
            print("Missing CSV columns:", sorted(missing_columns))
            return

        count = 0
        for row in reader:
            if not row.get("name"):
                continue
            try:
                price = float(row.get("price") or 0)
            except (TypeError, ValueError):
                print(f"Skipping invalid price for {row.get('name')}")
                continue

            db.session.add(
                Product(
                    name=row["name"].strip(),
                    category=(row.get("category") or "").strip(),
                    audience=(row.get("audience") or "unisex").strip(),
                    age_groups=(row.get("age_groups") or "all").strip(),
                    brand=(row.get("brand") or "").strip(),
                    description=(row.get("description") or "").strip(),
                    tags=(row.get("tags") or "").strip(),
                    face_shapes=(row.get("face_shapes") or "all").strip(),
                    sizes=(row.get("sizes") or "all").strip(),
                    occasion=(row.get("occasion") or "casual").strip(),
                    price=price,
                    merchant=(row.get("merchant") or "").strip() or None,
                    product_url=(row.get("product_url") or "").strip() or None,
                    image_url=(row.get("image_url") or "").strip() or None,
                    availability=(row.get("availability") or "unknown").strip(),
                )
            )
            count += 1

        db.session.commit()
        print(f"Fashion product catalogue loaded: {count} products.")


@app.route("/")
def home():
    return (
        render_template("index.html")
        if current_user.is_authenticated
        else render_template("login.html")
    )


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        photo = request.files.get("photo")

        # Validate email.
        if not email or len(email) > 150 or "@" not in email:
            return jsonify({"error": "Enter a valid email address."}), 400

        if User.query.filter_by(email=email).first():
            return jsonify({"error": "This email is already registered."}), 409

        # Require one camera image from the registration scan.
        if photo is None or not photo.filename:
            return jsonify(
                {"error": "Complete the live face scan before registering."}
            ), 400

        if photo.mimetype not in {"image/jpeg", "image/png", "image/webp"}:
            return jsonify({"error": "Invalid camera image format."}), 415

        image_bytes = photo.read()

        if not image_bytes or len(image_bytes) > 5 * 1024 * 1024:
            return jsonify({"error": "Invalid image or image exceeds 5 MB."}), 400

        # Estimate face shape once during registration.
        detector = None

        try:
            detector = FaceDetection()
            landmarks = detector.detect_face(image_bytes)

            if landmarks is None:
                return jsonify(
                    {
                        "error": "No face detected. Look directly at the camera and try again."
                    }
                ), 422

            face_shape = detector.get_face_shape(landmarks)

            if face_shape not in {
                "oval",
                "round",
                "square",
                "heart",
                "oblong",
                "diamond",
                "unknown",
            }:
                face_shape = "unknown"

        except Exception:
            app.logger.exception("Registration face detection failed")
            return jsonify({"error": "Face detection failed. Please try again."}), 500

        finally:
            if detector is not None:
                detector.close()

        # Save email and estimated face shape.
        # The original camera image is not saved.
        try:
            user = User(
                username=email,
                email=email,
                face_shape=face_shape,
                password_hash=generate_password_hash(secrets.token_urlsafe(32)),
            )

            db.session.add(user)
            db.session.commit()

            login_user(user)

            return jsonify(
                {
                    "message": "Your account was created successfully.",
                    "face_shape": face_shape,
                    "redirect": url_for("dashboard"),
                }
            ), 201

        except Exception:
            db.session.rollback()
            app.logger.exception("Account creation failed")

            return jsonify({"error": "Account creation failed. Please try again."}), 500

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        email = data.get("email", "").strip().lower()
        if not email or "@" not in email or len(email) > 150:
            return jsonify({"error": "Enter a valid email address."}), 400

        user = User.query.filter_by(email=email).first()
        generic = {"message": "If this email is registered, an OTP will be sent."}
        if user is None:
            return jsonify(generic), 200

        if not app.config.get("MAIL_USERNAME") or not app.config.get("MAIL_PASSWORD"):
            app.logger.error("Email credentials are not configured.")
            return jsonify(
                {"error": "Email service is not configured. Check .env."}
            ), 500

        otp = f"{secrets.randbelow(1_000_000):06d}"
        otp_hash = hashlib.sha256((otp + app.config["SECRET_KEY"]).encode()).hexdigest()
        session["login_otp_hash"] = otp_hash
        session["login_otp_email"] = email
        session["login_otp_expiry"] = int(time.time()) + 300
        session["login_otp_attempts"] = 0

        try:
            mail.send(
                Message(
                    subject="Your FaceStyle Login OTP",
                    recipients=[email],
                    body=(
                        f"Your FaceStyle login verification code is: {otp}\n\n"
                        "This code expires in 5 minutes. Do not share it with anyone."
                    ),
                )
            )
            return jsonify({**generic, "otp_required": True})
        except Exception:
            session.pop("login_otp_hash", None)
            session.pop("login_otp_email", None)
            session.pop("login_otp_expiry", None)
            session.pop("login_otp_attempts", None)
            app.logger.exception("OTP email delivery failed")
            return jsonify(
                {"error": "Could not send the OTP. Check your email configuration."}
            ), 500

    return render_template("login.html")


@app.route("/login/verify-otp", methods=["POST"])
def verify_login_otp():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    otp = data.get("otp", "").strip()

    saved_email = session.get("login_otp_email")
    saved_hash = session.get("login_otp_hash")
    expiry = session.get("login_otp_expiry")
    attempts = session.get("login_otp_attempts", 0)

    if not saved_hash or not saved_email or not expiry:
        return jsonify({"error": "Request a new OTP."}), 400

    if email != saved_email:
        return jsonify({"error": "Email does not match the OTP request."}), 400

    if time.time() > expiry:
        session.clear()
        return jsonify({"error": "OTP expired. Request a new code."}), 400

    if attempts >= 5:
        session.pop("login_otp_hash", None)
        session.pop("login_otp_email", None)
        session.pop("login_otp_expiry", None)
        session.pop("login_otp_attempts", None)
        return jsonify({"error": "Too many attempts. Request a new OTP."}), 429

    if len(otp) != 6 or not otp.isdigit():
        session["login_otp_attempts"] = attempts + 1
        return jsonify({"error": "Enter the six-digit OTP."}), 400

    submitted_hash = hashlib.sha256(
        (otp + app.config["SECRET_KEY"]).encode()
    ).hexdigest()

    if not hmac.compare_digest(submitted_hash, saved_hash):
        session["login_otp_attempts"] = attempts + 1
        return jsonify({"error": "Incorrect OTP."}), 401

    user = User.query.filter_by(email=email).first()

    if user is None:
        return jsonify({"error": "Account not found."}), 404

    session.pop("login_otp_hash", None)
    session.pop("login_otp_email", None)
    session.pop("login_otp_expiry", None)
    session.pop("login_otp_attempts", None)

    login_user(user)

    return jsonify({"message": "Login successful.", "redirect": url_for("dashboard")})


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return jsonify(
        {"message": "Logged out successfully.", "redirect": url_for("login")}
    )


@app.route("/fashion-catalogue")
@login_required
def fashion_catalogue():

    import json

    catalogue_path = (
        Path(__file__).resolve().parent
        / "dataset"
        / "fashion_images"
        / "fashion_products.json"
    )

    preference = request.args.get("preference", "men").strip().lower()

    allowed_preferences = {"men": "men", "women": "women", "unisex": "unisex"}

    if preference not in allowed_preferences:
        return jsonify({"error": "Invalid fashion collection."}), 400

    try:
        with catalogue_path.open("r", encoding="utf-8") as file:
            products = json.load(file)

        selected_products = [
            product
            for product in products
            if str(product.get("gender", "")).strip().lower()
            == allowed_preferences[preference]
        ]

        return jsonify(selected_products[:100])

    except FileNotFoundError:
        return jsonify({"error": "Fashion catalogue file not found."}), 404

    except Exception:
        app.logger.exception("Fashion catalogue loading failed")

        return jsonify({"error": "Could not load fashion catalogue."}), 500


@app.route("/analyze-face", methods=["POST"])
@login_required
def analyze_face():
    """Diagnostic endpoint. Registration itself uses the live camera scan."""
    photo = request.files.get("photo")
    if photo is None or not photo.filename:
        return jsonify({"error": "No image was provided."}), 400
    if photo.mimetype not in {"image/jpeg", "image/png", "image/webp"}:
        return jsonify({"error": "Only JPEG, PNG and WebP images are allowed."}), 415

    detector = None
    try:
        detector = FaceDetection()
        landmarks = detector.detect_face(photo.read())
        if landmarks is None:
            return jsonify(
                {"error": "No face detected. Try a clear front-facing image."}
            ), 422
        return jsonify(
            {
                "face_shape": detector.get_face_shape(landmarks),
                "message": "Face shape estimated successfully.",
            }
        )
    except Exception:
        app.logger.exception("Face analysis failed")
        return jsonify({"error": "Face analysis failed. Check your installation."}), 500
    finally:
        if detector is not None:
            detector.close()


@app.route("/products")
@login_required
def get_products():
    return jsonify([product.to_dict() for product in Product.query.all()])


@app.route("/health")
def health():
    return jsonify(
        {
            "status": "running",
            "application": "FaceStyle Fashion Recommendation System",
        }
    )


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "Image must not exceed 5 MB."}), 413


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        update_database()
        load_products()

    app.run(host="127.0.0.1", port=5000, debug=True)
