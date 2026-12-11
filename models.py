"""OOP model classes for the UNIMAS Food Court Ordering System."""
import math
from abc import ABC, abstractmethod
from datetime import datetime
from exceptions import ValidationError, AvailabilityError, PaymentError

class MenuItem(ABC):
    """Abstract parent class for every food and drink sold at a stall."""
    item_count = 0
    def __init__(self, item_id, name, price, available=True, icon="🍽️"):
        self.item_id = str(item_id)
        self.icon = icon
        self._name = ""
        self._price = 0.0
        self.name = name
        self.price = price
        self.available = bool(available)
        MenuItem.item_count += 1
    @property
    def name(self): return self._name
    @name.setter
    def name(self, value):
        if not isinstance(value, str) or not value.strip(): raise ValidationError("Menu item name cannot be empty.")
        self._name = value.strip()
    @property
    def price(self): return self._price
    @price.setter
    def price(self, value):
        if not self.valid_price(value): raise ValidationError("Price must be a number greater than zero.")
        self._price = round(float(value), 2)
    @staticmethod
    def valid_price(value):
        """Return True only when a price is a positive number."""
        try: return float(value) > 0
        except (TypeError, ValueError): return False
    @abstractmethod
    def display_details(self): """Return a human-readable item description."""
    @abstractmethod
    def get_item_type(self): """Return the item's category/type."""

class Food(MenuItem):
    """Child class representing a food menu item."""
    def __init__(self, item_id, name, price, food_type="Main dish", available=True, icon="🍽️"):
        super().__init__(item_id, name, price, available, icon); self.food_type = food_type
    def display_details(self):
        status = "Available" if self.available else "Unavailable"
        return f"{self.name} · {self.food_type} · RM{self.price:.2f} · {status}"
    def get_item_type(self): return "Food"

class SignatureFood(Food):
    """Grandchild class for a stall's signature dish; extends Food."""
    def __init__(self, item_id, name, price, food_type="Signature dish", available=True, badge="Stall favourite", icon="🍽️"):
        super().__init__(item_id, name, price, food_type, available, icon); self.badge = badge
    def display_details(self): return f"★ {super().display_details()} · {self.badge}"

class Drink(MenuItem):
    """Child class representing a drink menu item."""
    def __init__(self, item_id, name, price, drink_type="Cold drink", available=True, icon="🥤"):
        super().__init__(item_id, name, price, available, icon); self.drink_type = drink_type
    def display_details(self):
        status = "Available" if self.available else "Unavailable"
        return f"{self.name} · {self.drink_type} · RM{self.price:.2f} · {status}"
    def get_item_type(self): return "Drink"

class MenuCategory:
    """Groups menu items into categories such as Food and Drinks."""
    def __init__(self, category_id, name): self.category_id, self.name, self.items = category_id, name, []
    def add_item(self, item):
        if not isinstance(item, MenuItem): raise ValidationError("Only menu item objects can be added to a category.")
        self.items.append(item)

class FoodStall:
    """Represents one food court stall and owns its menu categories."""
    stall_count = 0
    def __init__(self, stall_id, name, description, categories, image="", icon="🍽️"):
        self.stall_id, self.name, self.description, self.categories = stall_id, name, description, categories
        self.image, self.icon = image, icon
        FoodStall.stall_count += 1
    def all_items(self): return [item for category in self.categories for item in category.items]
    def find_item(self, item_id): return next((i for i in self.all_items() if i.item_id == str(item_id)), None)
    def prepare(self): return f"{self.name}: preparing orders from this stall..."

class Customer:
    """Stores student details and their order history."""
    customer_count = 0
    def __init__(self, student_id, name, phone="", email=""):
        if not self.validate_student_id(student_id): raise ValidationError("Student ID is required (at least 3 characters).")
        self.student_id, self._name, self.phone, self.email = student_id.strip(), "", phone, email
        self.name = name
        self.order_history = []; Customer.customer_count += 1
    @property
    def name(self): return self._name
    @name.setter
    def name(self, value):
        if not isinstance(value, str) or not value.strip(): raise ValidationError("Customer name cannot be empty.")
        self._name = value.strip()
    @classmethod
    def get_customer_count(cls): return cls.customer_count
    @staticmethod
    def validate_student_id(student_id): return isinstance(student_id, str) and len(student_id.strip()) >= 3

class OrderItem:
    """One menu item and its quantity inside an order, with its own cooking status."""
    def __init__(self, menu_item, quantity, stall_name, stall_id=""):
        if not menu_item.available: raise AvailabilityError(f"{menu_item.name} is currently unavailable.")
        self.menu_item, self.stall_name, self.stall_id, self._quantity = menu_item, stall_name, stall_id, 1
        self.status = "Queued"  # Queued -> Cooking -> Ready
        self.quantity = quantity
    @property
    def quantity(self): return self._quantity
    @quantity.setter
    def quantity(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1: raise ValidationError("Quantity must be a positive whole number.")
        if value > 99: raise ValidationError("Quantity cannot be more than 99 per item.")
        self._quantity = value
    @property
    def subtotal(self): return round(self.menu_item.price * self.quantity, 2)

class Order:
    """Stores order items, status and the calculated total."""
    order_count = 0
    STATUS_FLOW = ("Queued", "Cooking", "Ready")
    def __init__(self, customer):
        Order.order_count += 1
        self.order_id = f"UNI{datetime.now():%y%m%d%H%M%S}{Order.order_count:02d}"
        self.created_at, self.customer, self.items, self.status = datetime.now(), customer, [], "Pending"
    def add_item(self, menu_item, quantity, stall_name, stall_id=""): self.items.append(OrderItem(menu_item, quantity, stall_name, stall_id))
    def set_stall_status(self, stall_id, status):
        """Update every item this order has from one stall (Queued, Cooking or Ready)."""
        if status not in self.STATUS_FLOW: raise ValidationError("Status must be Queued, Cooking or Ready.")
        lines = [x for x in self.items if x.stall_id == stall_id]
        if not lines: raise ValidationError("This order has no items from that stall.")
        for line in lines: line.status = status
        self.refresh_status()
    def refresh_status(self):
        """Work out the overall order status from the status of every stall's items."""
        states = {x.status for x in self.items}
        if states == {"Ready"}: self.status = "Ready for pickup"
        elif states == {"Queued"}: self.status = "Order received"
        else: self.status = "In progress"
    def stall_progress(self):
        """Group the items by stall so a student can see which stall is cooking or done."""
        groups = {}
        for x in self.items:
            g = groups.setdefault(x.stall_id, {"stall_id": x.stall_id, "stall": x.stall_name, "status": x.status, "items": []})
            g["items"].append({"name": x.menu_item.name, "quantity": x.quantity})
        return list(groups.values())
    def tracking(self):
        """Dictionary used by the order-tracking page and the staff page."""
        return {"order_id": self.order_id, "student": self.customer.name, "student_id": self.customer.student_id,
                "time": self.created_at.strftime("%I:%M %p"), "total": self.total, "status": self.status,
                "stalls": self.stall_progress()}
    def remove_item(self, index):
        if index < 0 or index >= len(self.items): raise ValidationError("Cart item was not found.")
        self.items.pop(index)
    @property
    def total(self): return round(sum(line.subtotal for line in self.items), 2)
    def summary(self):
        return [{"name": x.menu_item.name, "stall": x.stall_name, "quantity": x.quantity, "price": x.menu_item.price, "subtotal": x.subtotal} for x in self.items]

class Staff:
    """Food court staff who can prepare an order."""
    def __init__(self, staff_id, name, position="Food court staff"): self.staff_id, self.name, self.position = staff_id, name, position
    def prepare_order(self, order, stall_id=None):
        """Mark the whole order (or one stall's part of it) as cooking."""
        for sid in ({x.stall_id for x in order.items} if stall_id is None else {stall_id}): order.set_stall_status(sid, "Cooking")
        return f"{self.name} is preparing order {order.order_id}."
    def mark_ready(self, order, stall_id):
        """Mark one stall's part of the order as cooked and ready for pickup."""
        order.set_stall_status(stall_id, "Ready")
        return f"{self.name}: {order.order_id} is ready from stall {stall_id}."

class Admin(Staff):
    """Staff subclass with menu administration privileges."""
    def __init__(self, staff_id, name, username): super().__init__(staff_id, name, "Administrator"); self.username = username
    def update_item_availability(self, item, available): item.available = bool(available)

class Payment(ABC):
    """Abstract parent for payment methods."""
    def __init__(self, amount):
        if amount <= 0: raise PaymentError("Payment amount must be greater than zero.")
        self.amount, self.status = round(float(amount), 2), "Pending"
    @abstractmethod
    def process_payment(self, details): """Process a payment using method-specific details."""
    @abstractmethod
    def payment_method(self): """Return the payment method name."""

class CashPayment(Payment):
    """Processes a cash payment and calculates change."""
    def __init__(self, amount): super().__init__(amount); self.change = 0.0
    def process_payment(self, details):
        try: received = float(details)
        except (TypeError, ValueError): raise PaymentError("Enter a valid cash amount.")
        if not math.isfinite(received): raise PaymentError("Enter a valid cash amount.")
        if received < self.amount: raise PaymentError("Cash received is less than the order total.")
        self.change = round(received - self.amount, 2); self.status = "Successful"
        return {"method": self.payment_method(), "change": self.change, "status": self.status}
    def payment_method(self): return "Cash"

class QRPayment(Payment):
    """Processes a QR payment using a transaction/reference ID."""
    def __init__(self, amount): super().__init__(amount)
    def process_payment(self, details):
        if not isinstance(details, str) or not details.strip(): raise PaymentError("Please enter a QR transaction/reference ID.")
        self.status = "Successful"
        return {"method": self.payment_method(), "reference": details.strip(), "status": self.status}
    def payment_method(self): return "QR Payment"

class Receipt:
    """Builds a receipt dictionary for a completed transaction."""
    def __init__(self, order, payment_result): self.order, self.payment_result, self.receipt_date = order, payment_result, datetime.now()
    def generate(self):
        return {"receipt_id": "REC-" + self.order.order_id, "order_id": self.order.order_id,
                "date": self.receipt_date.strftime("%d %b %Y, %I:%M %p"), "student": self.order.customer.name,
                "student_id": self.order.customer.student_id, "items": self.order.summary(),
                "total": self.order.total, "payment": self.payment_result}

class Feedback:
    """Stores a student's rating and comment after an order."""
    def __init__(self, rating, comment): self._rating, self.comment = 1, comment; self.rating = rating
    @property
    def rating(self): return self._rating
    @rating.setter
    def rating(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5: raise ValidationError("Feedback rating must be from 1 to 5.")
        self._rating = value
