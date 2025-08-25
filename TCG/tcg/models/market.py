from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from .card import CardType, CardCondition, CardGrading
from .accounts import User

class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField()
    image = models.ImageField(upload_to='products/', blank=True, null=True)

    class Meta:
        abstract = True


class CardProduct(Product):
    card_type = models.ForeignKey(CardType, on_delete=models.CASCADE, blank=True, null=True)
    condition = models.ForeignKey(CardCondition, on_delete=models.CASCADE, blank=True, null=True)
    grading = models.ForeignKey(CardGrading, on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return self.name


class DisplayProduct(Product):
    display_type = models.CharField(max_length=100)
    # No additional fields for display products

    def __str__(self):
        return f"{self.display_type} display for {self.name}"


class ShoppingBasket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Basket for {self.user.username}"

    def get_total_price(self):
        return sum(item.get_total_price() for item in self.items.all())

    def get_total_items(self):
        return sum(item.quantity for item in self.items.all())


class BasketItem(models.Model):
    basket = models.ForeignKey(ShoppingBasket, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(CardProduct, on_delete=models.CASCADE, blank=True, null=True)
    display_product = models.ForeignKey(DisplayProduct, on_delete=models.CASCADE, blank=True, null=True)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        if self.product:
            return f"{self.quantity} of {self.product.name}"
        elif self.display_product:
            return f"{self.quantity} of {self.display_product.name}"
        return "Unknown product"

    def get_total_price(self):
        if self.product:
            return self.product.price * self.quantity
        elif self.display_product:
            return self.display_product.price * self.quantity
        return 0


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    basket = models.OneToOneField(ShoppingBasket, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_paid = models.BooleanField(default=False)

    def __str__(self):
        return f"Order {self.id} by {self.user.username}"


class Payment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=50)

    def __str__(self):
        return f"Payment of {self.amount} for order {self.order.id}"