from datetime import date, timedelta
import random
from extensions import db
from models import User, Category, Transaction, Budget

DEFAULT_EXPENSE_CATEGORIES = [
    {"name": "Food", "icon": "utensils", "color": "#7465E8"},
    {"name": "Shopping", "icon": "shopping-bag", "color": "#A69BF5"},
    {"name": "Transportation", "icon": "car", "color": "#3B82F6"},
    {"name": "Education", "icon": "graduation-cap", "color": "#22B07D"},
    {"name": "Entertainment", "icon": "film", "color": "#F59E0B"},
    {"name": "Healthcare", "icon": "heart-pulse", "color": "#EF6461"},
    {"name": "Bills", "icon": "receipt", "color": "#06B6D4"},
    {"name": "Others", "icon": "layers", "color": "#8990A5"},
]

DEFAULT_INCOME_CATEGORIES = [
    {"name": "Salary", "icon": "briefcase", "color": "#22B07D"},
    {"name": "Freelance", "icon": "laptop", "color": "#7465E8"},
    {"name": "Investments", "icon": "trending-up", "color": "#3B82F6"},
    {"name": "Other Income", "icon": "wallet", "color": "#A69BF5"},
]


def ensure_default_categories(user_id: int) -> dict:
    existing = Category.query.filter_by(user_id=user_id).all()
    existing_keys = {(c.name.lower(), c.type) for c in existing}
    created = []

    for cat in DEFAULT_EXPENSE_CATEGORIES:
        if (cat["name"].lower(), "expense") not in existing_keys:
            c = Category(
                user_id=user_id,
                name=cat["name"],
                icon=cat["icon"],
                color=cat["color"],
                type="expense",
                is_default=True,
            )
            db.session.add(c)
            created.append(c)

    for cat in DEFAULT_INCOME_CATEGORIES:
        if (cat["name"].lower(), "income") not in existing_keys:
            c = Category(
                user_id=user_id,
                name=cat["name"],
                icon=cat["icon"],
                color=cat["color"],
                type="income",
                is_default=True,
            )
            db.session.add(c)
            created.append(c)

    if created:
        db.session.commit()

    all_cats = Category.query.filter_by(user_id=user_id).all()
    return {(c.name, c.type): c for c in all_cats}


def _shift_month(year: int, month: int, delta: int) -> tuple[int, int]:
    total = year * 12 + (month - 1) + delta
    return total // 12, (total % 12) + 1


def seed_demo_user() -> None:
    demo_email = "alex.morgan@spendsmart.app"
    existing = User.query.filter_by(email=demo_email).first()
    if existing:
        return

    user = User(
        full_name="Alex Morgan",
        email=demo_email,
        currency="INR",
        theme="light",
        notify_budget_alerts=True,
        notify_weekly_summary=True,
        notify_transaction_alerts=False,
    )
    user.set_password("Demo@1234")
    db.session.add(user)
    db.session.commit()

    cat_map = ensure_default_categories(user.id)
    today = date.today()

    rng = random.Random(42)

    expense_templates = [
        ("Food", "Whole Foods Market", 1850, 3200, "UPI"),
        ("Food", "Blue Tokai Coffee", 380, 720, "UPI"),
        ("Food", "Swiggy Dinner Order", 650, 1450, "Credit Card"),
        ("Shopping", "Uniqlo Apparel", 2400, 5200, "Credit Card"),
        ("Shopping", "Amazon Electronics", 1800, 6400, "Debit Card"),
        ("Transportation", "Uber Airport Ride", 650, 1250, "UPI"),
        ("Transportation", "Metro & Fuel Top-up", 1200, 2800, "Debit Card"),
        ("Education", "Coursera Specialization", 1900, 3900, "Credit Card"),
        ("Entertainment", "PVR IMAX Tickets", 850, 1800, "UPI"),
        ("Entertainment", "Spotify & Netflix", 649, 999, "Credit Card"),
        ("Healthcare", "Apollo Pharmacy", 480, 1650, "UPI"),
        ("Bills", "Electricity & Fiber Net", 2600, 4200, "Bank Transfer"),
        ("Others", "Home Supplies & Misc", 700, 1900, "Cash"),
    ]

    transactions_to_add = []

    for offset in range(-5, 1):
        y, m = _shift_month(today.year, today.month, offset)
        max_day = today.day if offset == 0 else 28

        # Monthly salary on 1st
        transactions_to_add.append(
            Transaction(
                user_id=user.id,
                category_id=cat_map[("Salary", "income")].id,
                title="Monthly Tech Salary",
                amount=95000,
                transaction_type="income",
                date=date(y, m, 1),
                payment_method="Bank Transfer",
                description="Monthly salary credit",
            )
        )

        # Freelance income around mid-month
        if offset % 2 == 0 or offset == 0:
            f_day = min(14, max_day)
            transactions_to_add.append(
                Transaction(
                    user_id=user.id,
                    category_id=cat_map[("Freelance", "income")].id,
                    title="UI/UX Consulting Sprint",
                    amount=rng.randint(18000, 28000),
                    transaction_type="income",
                    date=date(y, m, f_day),
                    payment_method="Bank Transfer",
                    description="Client design retainer",
                )
            )

        # Dividends / Investments
        if offset in (-3, -1, 0):
            i_day = min(18, max_day)
            transactions_to_add.append(
                Transaction(
                    user_id=user.id,
                    category_id=cat_map[("Investments", "income")].id,
                    title="Index Fund Dividend",
                    amount=rng.randint(4200, 7500),
                    transaction_type="income",
                    date=date(y, m, i_day),
                    payment_method="Bank Transfer",
                    description="Quarterly portfolio payout",
                )
            )

        # Expenses
        for cat_name, title, low, high, method in expense_templates:
            if offset == 0 and rng.random() < 0.15:
                continue
            day = rng.randint(1, max(1, max_day))
            transactions_to_add.append(
                Transaction(
                    user_id=user.id,
                    category_id=cat_map[(cat_name, "expense")].id,
                    title=title,
                    amount=rng.randint(low, high),
                    transaction_type="expense",
                    date=date(y, m, day),
                    payment_method=method,
                    description=f"{cat_name} expense",
                )
            )

    db.session.add_all(transactions_to_add)

    # Current month budgets
    budget_limits = {
        "Food": 8000,
        "Shopping": 10000,
        "Transportation": 5000,
        "Education": 5000,
        "Entertainment": 3500,
        "Healthcare": 3000,
        "Bills": 5500,
        "Others": 3000,
    }
    for cat_name, limit_val in budget_limits.items():
        db.session.add(
            Budget(
                user_id=user.id,
                category_id=cat_map[(cat_name, "expense")].id,
                month=today.month,
                year=today.year,
                amount_limit=limit_val,
            )
        )

    db.session.commit()
