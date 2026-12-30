from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    currency = db.Column(db.String(10), default="INR", nullable=False)
    theme = db.Column(db.String(20), default="light", nullable=False)
    notify_budget_alerts = db.Column(db.Boolean, default=True, nullable=False)
    notify_weekly_summary = db.Column(db.Boolean, default=True, nullable=False)
    notify_transaction_alerts = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    categories = db.relationship(
        "Category", backref="user", lazy=True, cascade="all, delete-orphan"
    )
    transactions = db.relationship(
        "Transaction", backref="user", lazy=True, cascade="all, delete-orphan"
    )
    budgets = db.relationship(
        "Budget", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "currency": self.currency,
            "theme": self.theme,
            "notify_budget_alerts": self.notify_budget_alerts,
            "notify_weekly_summary": self.notify_weekly_summary,
            "notify_transaction_alerts": self.notify_transaction_alerts,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(80), nullable=False)
    icon = db.Column(db.String(50), default="tag", nullable=False)
    color = db.Column(db.String(20), default="#7465E8", nullable=False)
    type = db.Column(db.String(20), default="expense", nullable=False)  # 'expense' | 'income'
    is_default = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    transactions = db.relationship("Transaction", backref="category", lazy=True)
    budgets = db.relationship(
        "Budget", backref="category", lazy=True, cascade="all, delete-orphan"
    )

    __table_args__ = (
        db.UniqueConstraint("user_id", "name", "type", name="uq_user_category_name_type"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "icon": self.icon,
            "color": self.color,
            "type": self.type,
            "is_default": self.is_default,
        }


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id"), nullable=False, index=True
    )
    title = db.Column(db.String(160), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)  # 'income' | 'expense'
    date = db.Column(db.Date, nullable=False, index=True)
    payment_method = db.Column(db.String(50), default="UPI", nullable=False)
    description = db.Column(db.Text, default="", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else "Others",
            "category_icon": self.category.icon if self.category else "tag",
            "category_color": self.category.color if self.category else "#7465E8",
            "title": self.title,
            "amount": float(self.amount),
            "transaction_type": self.transaction_type,
            "date": self.date.isoformat(),
            "payment_method": self.payment_method,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Budget(db.Model):
    __tablename__ = "budgets"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id"), nullable=False, index=True
    )
    month = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    amount_limit = db.Column(db.Numeric(12, 2), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    __table_args__ = (
        db.UniqueConstraint(
            "user_id", "category_id", "month", "year", name="uq_user_budget_cat_period"
        ),
    )

    def to_dict(self, spent: float = 0.0) -> dict:
        limit_val = float(self.amount_limit)
        remaining = round(limit_val - spent, 2)
        utilization = round((spent / limit_val) * 100, 1) if limit_val > 0 else 0.0
        return {
            "id": self.id,
            "user_id": self.user_id,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else "Others",
            "category_icon": self.category.icon if self.category else "tag",
            "category_color": self.category.color if self.category else "#7465E8",
            "month": self.month,
            "year": self.year,
            "amount_limit": limit_val,
            "spent": round(spent, 2),
            "remaining": remaining,
            "utilization": utilization,
        }
