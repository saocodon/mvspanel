from django.db import models

# Create your models here.
class Address(models.Model):
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True, null=True)
    locality = models.CharField(max_length=100, blank=True, null=True)  # quận/huyện
    city = models.CharField(max_length=100)
    administrative_area = models.CharField(max_length=100, blank=True, null=True)  # tỉnh/bang
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    country_code = models.CharField(max_length=2)  # ISO 3166-1 alpha-2

    def __str__(self):
        return f"{self.address_line1}, {self.city}, {self.country_code}"

class DentalClinic(models.Model):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    owner = models.CharField(max_length=100, null=True, blank=True)
    address = models.OneToOneField(Address, on_delete=models.CASCADE)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name
