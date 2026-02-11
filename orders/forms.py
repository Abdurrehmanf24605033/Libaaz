from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'first_name', 'last_name', 'phone', 'email',
            'address_line_1', 'address_line_2', 'country', 'state', 'city',
            'order_note', 'address_lat', 'address_lng',
        ]
        widgets = {
            'address_line_1': forms.TextInput(attrs={'id': 'id_address_line_1', 'class': 'form-control', 'placeholder': 'Street address or search on map'}),
            'address_line_2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apartment, suite, etc. (optional)'}),
            'city': forms.TextInput(attrs={'id': 'id_city', 'class': 'form-control'}),
            'state': forms.TextInput(attrs={'id': 'id_state', 'class': 'form-control'}),
            'country': forms.TextInput(attrs={'id': 'id_country', 'class': 'form-control'}),
            'order_note': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'address_lat': forms.HiddenInput(attrs={'id': 'id_address_lat'}),
            'address_lng': forms.HiddenInput(attrs={'id': 'id_address_lng'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in ('last_name', 'address_lat', 'address_lng', 'address_line_2', 'order_note', 'city', 'state', 'country'):
            if f in self.fields:
                self.fields[f].required = False
        for name, field in self.fields.items():
            if name not in ('address_lat', 'address_lng') and 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'