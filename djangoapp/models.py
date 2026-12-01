
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


# 1. STUDENT
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    student_id = models.CharField(max_length=20, unique=True)

    profile_image = models.ImageField(
        upload_to='profile_images/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.student_id


# 2. FOOD CATEGORY
class FoodCategory(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


# 3. FOOD ITEM
class FoodItem(models.Model):
    category = models.ForeignKey(
        FoodCategory,
        on_delete=models.PROTECT,
        related_name="food_items"
    )
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    description = models.TextField(blank=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# 4. FOOD ORDER
class FoodOrder(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    order_date = models.DateTimeField(default=timezone.now, editable=False)
    pickup_time = models.TimeField()
    instructions = models.TextField(blank=True)

    # Order-level add-ons
    cheese = models.BooleanField(default=False)
    sauce = models.BooleanField(default=False)
    fries = models.BooleanField(default=False)

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Preparing", "Preparing"),
        ("Ready", "Ready"),
        ("Completed", "Completed"),
        ("Cancelled", "Cancelled")
    ]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    def __str__(self):
        return f"Order #{self.id}"

# 5. ORDER ITEM
class OrderItem(models.Model):
    order = models.ForeignKey(
        FoodOrder,
        on_delete=models.CASCADE,
        related_name="items"
    )

    food_item = models.ForeignKey(
        FoodItem,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    # Price saved when the order is placed
    unit_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    cheese = models.BooleanField(default=False)
    sauce = models.BooleanField(default=False)
    fries = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.food_item.name} x {self.quantity}"

    @property
    def subtotal(self):
        return self.unit_price * self.quantity


# 6. FEEDBACK
class Feedback(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    order = models.ForeignKey(
        FoodOrder,
        on_delete=models.CASCADE
    )

    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    comments = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback - {self.rating}/5"


# 7. DOCUMENT
class Document(models.Model):
    title = models.CharField(max_length=100)
    uploaded_file = models.FileField(
        upload_to="documents/"
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
