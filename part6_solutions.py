r"""Solutions for the four optional Part 6 Django ORM challenges.

Load with:
    Get-Content .\part6_solutions.py | python manage.py shell

The price update and purchase function change rows only when explicitly
called. No Product or Category rows are created by this file.
"""

from decimal import Decimal

from django.db.models import Case, DecimalField, F, Q, Value, When
from django.db.models.lookups import GreaterThan

from core.models import Product


# Challenge 1: Electronics above 10,000 THB OR discounted outside China.
challenge_1_products = Product.objects.filter(
    Q(category__name="Electronics", price__gt=Decimal("10000.00"))
    | (
        Q(status="DISCOUNTED")
        & ~Q(warehouse_country="China")
    )
)
print("Challenge 1 SQL:", challenge_1_products.query)
print("Challenge 1 products:", list(challenge_1_products))


# Challenge 2: at/below each product's reorder point, or promotional stock
# below twice that product's reorder point.
challenge_2_products = Product.objects.filter(
    Q(stock_quantity__lte=F("reorder_level"))
    | (
        Q(is_promotional=True)
        & Q(stock_quantity__lt=F("reorder_level") * 2)
    )
)
print("Challenge 2 SQL:", challenge_2_products.query)
print("Challenge 2 stock alerts:", list(challenge_2_products))


# Challenge 3: bulk 15% increase for Gadgets, capped at each row's ceiling.
# GreaterThan compares the calculated new price with max_allowed_price in SQL.
def increase_gadgets_prices():
    capped_price = Case(
        When(
            condition=GreaterThan(
                F("price") * Value(Decimal("1.15")),
                F("max_allowed_price"),
            ),
            then=F("max_allowed_price"),
        ),
        default=F("price") * Value(Decimal("1.15")),
        output_field=DecimalField(max_digits=10, decimal_places=2),
    )
    return Product.objects.filter(category__name="Gadgets").update(
        price=capped_price
    )


# Challenge 4: atomic guarded purchase. Returns 1 if the row was updated;
# returns 0 when the product is absent or has insufficient stock.
def purchase_product(product_id, quantity):
    if quantity <= 0:
        raise ValueError("quantity must be a positive integer")

    return Product.objects.filter(
        pk=product_id,
        stock_quantity__gte=quantity,
    ).update(
        stock_quantity=F("stock_quantity") - quantity,
        total_sold=F("total_sold") + quantity,
        total_revenue=F("total_revenue") + F("price") * quantity,
    )


print("Challenge 3: call increase_gadgets_prices() to apply the bulk update.")
print("Challenge 4: call purchase_product(product_id, quantity); 1 means success, 0 means no stock update.")
