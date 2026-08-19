from django.db import models
from django.utils import timezone
from products.models import Product

class Sale(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sales')
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField(default=timezone.now)

    def total_revenue(self):
        return self.quantity * self.price

    def __str__(self):
        return f"Sale of {self.quantity} x {self.product.name}"

    class Meta:
        ordering = ['-date']
