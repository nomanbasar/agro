from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLE_CHOICES = (('farmer', 'Farmer'), ('buyer', 'Buyer'))
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15)
    approved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

class Produce(models.Model):
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='produce')
    item = models.CharField(max_length=50)
    qty = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    added_on = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.item} - {self.qty}kg"

class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'), ('confirmed', 'Confirmed'),
        ('delivered', 'Delivered'), ('cancelled', 'Cancelled')
    )
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    produce = models.ForeignKey(Produce, on_delete=models.CASCADE)
    qty = models.PositiveIntegerField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    ordered_at = models.DateTimeField(auto_now_add=True)

class Message(models.Model):
    title = models.CharField(max_length=100)
    body = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)