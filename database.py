from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()



class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(80),
        nullable=False
    )

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False,
        index=True
    )

    phone_number = db.Column(
        db.String(20),
        unique=True,
        nullable=True,
        index=True
    )
    face_shape = db.Column(
    db.String(30),
    nullable=True,
    default=None
    )
    age_group = db.Column(
    db.String(20),
    nullable=True,
    default=None
)
    audience = db.Column(
    db.String(20),
    nullable=True,
    default=None
)

    password_hash = db.Column(
        db.String(255),
        nullable=True,
        default=None
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    passkeys = db.relationship(
        "PasskeyCredential",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )   



class PasskeyCredential(db.Model):

    __tablename__ = "passkey_credentials"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    credential_id = db.Column(
        db.String(1024),
        unique=True,
        nullable=False
    )

    public_key = db.Column(
        db.Text,
        nullable=False
    )

    sign_count = db.Column(
        db.BigInteger,
        default=0,
        nullable=False
    )

    transports = db.Column(
        db.Text,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class Product(db.Model):

    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(150), nullable=False)

    category = db.Column(db.String(100), nullable=False)

    audience = db.Column(db.String(30), default="unisex")

    age_groups = db.Column(db.String(200), default="all")

    brand = db.Column(db.String(100))

    description = db.Column(db.Text)

    tags = db.Column(db.String(500))

    face_shapes = db.Column(db.String(200), default="all")

    sizes = db.Column(db.String(200), default="all")

    occasion = db.Column(db.String(200), default="casual")

    price = db.Column(db.Float, default=0)
    merchant = db.Column(db.String(50), nullable=True)

    product_url = db.Column(db.Text, nullable=True)

    image_url = db.Column(db.Text, nullable=True)

    availability = db.Column(db.String(30), default="unknown")

    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "audience": self.audience,
            "age_groups": self.age_groups,
            "brand": self.brand,
            "description": self.description,
            "tags": self.tags,
            "face_shapes": self.face_shapes,
            "sizes": self.sizes,
            "occasion": self.occasion,
            "price": self.price,
            "merchant": self.merchant,
            "product_url": self.product_url,
            "image_url": self.image_url,
            "availability": self.availability
        }
