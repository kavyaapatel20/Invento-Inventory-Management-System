from django.db import models
from django.utils import timezone
from products.models import Product
from suppliers.models import Supplier

class Purchase(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='purchases')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='purchases')
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField(default=timezone.now)

    def total_cost(self):
        return self.quantity * self.price

    def __str__(self):
        return f"Purchase of {self.quantity} x {self.product.name} from {self.supplier.name}"

    class Meta:
        ordering = ['-date']
