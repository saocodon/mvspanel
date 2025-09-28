from django import forms
from .models import DentalClinic, Address

class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = [
            "address_line1", "address_line2", "locality", "city",
            "administrative_area", "postal_code", "country_code"
        ]

class DentalClinicForm(forms.ModelForm):
    class Meta:
        model = DentalClinic
        fields = ["name", "phone", "email", "owner", "notes"]
