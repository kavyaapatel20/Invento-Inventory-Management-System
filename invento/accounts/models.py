from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('Admin', 'Admin'),
        ('Manager', 'Manager'),
        ('Staff', 'Staff'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='Staff')

    def is_admin(self):
        return self.role == 'Admin'

    def is_manager(self):
        return self.role == 'Manager'

    def is_staff_user(self):
        return self.role == 'Staff'

    def __str__(self):
        return f"{self.username} ({self.role})"
