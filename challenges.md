# Part 6: Advanced Challenge Exercises (Q Objects & F Expressions)

These solutions use the `Category` and `Product` schema from the lab
(Context Schema for Challenge Exercises). All the logic runs **inside the
database**, so there are no Python loops over records and no race conditions.

Every solution below was tested on a small sample dataset in a separate
throwaway Django project. The tests include edge cases such as a price of
exactly 10,000, stock exactly equal to the reorder level, and buying exactly
the remaining stock.

```python
from decimal import Decimal
from django.db.models import Q, F, Case, When, DecimalField
from shop.models import Product   # app that contains the lab's Product model
```

---

## Challenge 1: Advanced Conditional Search & Nested Logic (Q Objects)

**Solution**

```python
products = Product.objects.filter(
    Q(category__name="Electronics", price__gt=10000)
    | (Q(status="DISCOUNTED") & ~Q(warehouse_country="China"))
)
```

**Explanation**

- Condition 1 is `category = 'Electronics' AND price > 10000`. Two keyword
  arguments inside one `Q(...)` are joined with AND. `price__gt` means
  *strictly greater than*, so a product priced exactly 10,000 is not returned.
- Condition 2 is `status = 'DISCOUNTED' AND warehouse_country != 'China'`.
  `~Q(...)` is NOT, and `&` is AND.
- The two conditions are joined with `|` (OR). The brackets make the nesting
  clear.
- Django builds one SQL query:
  `WHERE (category.name = 'Electronics' AND price > 10000) OR (status = 'DISCOUNTED' AND NOT (warehouse_country = 'China'))`.

---

## Challenge 2: Dynamic Stock Threshold Alert (F Expression + Q Object)

**Solution**

```python
alerts = Product.objects.filter(
    Q(stock_quantity__lte=F("reorder_level"))
    | Q(is_promotional=True, stock_quantity__lt=F("reorder_level") * 2)
)
```

**Explanation**

- `F("reorder_level")` points to another column **of the same row**. Every
  product is compared with its own threshold, which a fixed number like `10`
  cannot do.
- Rule 1: `stock_quantity <= reorder_level`.
- Rule 2: the product is on promotion and `stock_quantity < reorder_level * 2`.
  `F("reorder_level") * 2` is calculated by the database.
- The two rules are joined with `|` (OR). The comparison is made in SQL, so
  Python never loads all products into memory.
- Edge cases checked: stock equal to the reorder level is included (Rule 1),
  and a promotional product with stock exactly `reorder_level * 2` is not
  included, because Rule 2 uses `<` and not `<=`.

---

## Challenge 3: Atomic Price Increase with Safety Ceiling (F Expression + Case/When)

**Solution**

```python
updated_rows = Product.objects.filter(category__name="Gadgets").update(
    price=Case(
        When(
            price__gt=F("max_allowed_price") / Decimal("1.15"),
            then=F("max_allowed_price"),
        ),
        default=F("price") * Decimal("1.15"),
        output_field=DecimalField(max_digits=10, decimal_places=2),
    )
)
```

**Explanation**

- One `UPDATE` statement changes every Gadget. No Python loop is used.
- The new price would be `price * 1.15`. It is higher than the ceiling when
  `price * 1.15 > max_allowed_price`, which is the same as
  `price > max_allowed_price / 1.15`. That is the `When` condition.
- `When(...)` is true: set the price to `max_allowed_price` (the cap).
- `default`: set the price to `price * 1.15` (a normal 15% increase).
- `Decimal("1.15")` is used instead of the float `1.15` so money is not
  affected by floating point errors. `output_field` tells Django the result
  is a decimal.
- Tested: price 100 with ceiling 200 becomes 115; price 100 with ceiling 110
  becomes 110 (capped); price 100 with ceiling 115 becomes exactly 115;
  products in other categories are not touched.
- An alternative is `Least(F("price") * Decimal("1.15"), F("max_allowed_price"))`
  from `django.db.models.functions`. `Case/When` is used because the
  challenge asks for it.

---

## Challenge 4: Atomic Purchase Guard Constraint (Race Condition Prevention)

**Solution**

```python
def purchase(product_id, quantity):
    """Buy `quantity` units. Returns True on success, False if stock is too low."""
    rows_updated = Product.objects.filter(
        pk=product_id,
        stock_quantity__gte=quantity,          # the guard condition
    ).update(
        stock_quantity=F("stock_quantity") - quantity,
        total_sold=F("total_sold") + quantity,
        total_revenue=F("total_revenue") + F("price") * quantity,
    )
    return rows_updated == 1
```

**Explanation**

- The whole purchase is **one SQL UPDATE**:
  `UPDATE product SET stock_quantity = stock_quantity - X, total_sold = total_sold + X, total_revenue = total_revenue + price * X WHERE id = ? AND stock_quantity >= X`.
- The guard `stock_quantity >= X` is inside the `WHERE` clause, so the
  database checks it and updates the row in the same atomic step.
- A Python check like `if product.stock_quantity >= X:` is unsafe. Two
  customers can both read `stock = 5`, both pass the check, and both buy 5, so
  the stock goes to -5. This is a race condition. With the single UPDATE, the
  second customer's UPDATE runs after the first one has finished, sees the
  new stock, and updates 0 rows.
- If the guard fails, no row matches, so `update()` returns `0` and nothing
  is changed. The function returns `False`.
- `F("price") * quantity` calculates revenue from the price stored in the
  database at the moment of the purchase.
- Tested: stock 10, price 500: buying 3 gives stock 7, sold 3, revenue 1500;
  buying 8 fails and changes nothing; buying the remaining 7 gives stock 0,
  sold 10, revenue 5000.
