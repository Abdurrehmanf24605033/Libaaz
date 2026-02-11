from django.db import models


class DeliveryBoy(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    picture = models.ImageField(upload_to="delivery_boys/", blank=True, null=True)
    id_card_cnic = models.CharField(max_length=50, blank=True, help_text="CNIC / ID card number")
    vehicle = models.CharField(max_length=100, blank=True)
    license = models.CharField(max_length=100, blank=True)
    current_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_online = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.phone})"
