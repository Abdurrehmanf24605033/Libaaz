from django import forms

from accounts.models import Account
from category.models import Category
from core.models import Coupon, Setting
from orders.models import Order as OrderModel
from store.models import Deal, HeroSliderProduct, Product, TeamMember, MegaSale

from .models import DeliveryBoy


def _add_bootstrap_classes(form, select_class="form-select"):
    """Add form-control / form-select to all form widgets."""
    for name, field in form.fields.items():
        if field.widget.__class__.__name__ in ("Select", "NullBooleanSelect"):
            field.widget.attrs.setdefault("class", select_class)
        else:
            field.widget.attrs.setdefault("class", "form-control")


class ProductForm(forms.ModelForm):
    """Admin-facing form for creating/updating products."""

    class Meta:
        model = Product
        fields = [
            "product_name",
            "slug",
            "description",
            "price",
            "images",
            "stock",
            "is_available",
            "category",
            "season",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["category_name", "slug", "description", "cat_image"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)


class DealForm(forms.ModelForm):
    class Meta:
        model = Deal
        fields = [
            "title",
            "slug",
            "deal_type",
            "product",
            "headline",
            "badge_text",
            "description",
            "discount_percent",
            "is_active",
            "start_date",
            "end_date",
        ]
        widgets = {
            "start_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "end_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)


class HeroSliderProductForm(forms.ModelForm):
    class Meta:
        model = HeroSliderProduct
        fields = ["product", "sort_order", "discount_percent", "is_active"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)
        self.fields["product"].queryset = Product.objects.filter(is_available=True).select_related("category")


class UserAdminForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ["first_name", "last_name", "email", "phone_number", "role", "is_active", "is_staff"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)


class OrderAdminForm(forms.ModelForm):
    class Meta:
        model = OrderModel
        fields = ["status", "tracking_number"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)


class CouponForm(forms.ModelForm):
    class Meta:
        model = Coupon
        fields = [
            "code",
            "discount_type",
            "value",
            "min_purchase",
            "expiry_date",
            "usage_limit",
            "is_active",
        ]
        widgets = {
            "expiry_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)


class TeamMemberForm(forms.ModelForm):
    class Meta:
        model = TeamMember
        fields = [
            'name', 'role', 'short_bio', 'bio', 'photo',
            'experience_years', 'specialization',
            'address', 'city', 'location', 'phone', 'email',
            'whatsapp', 'instagram', 'facebook', 'youtube',
            'available_hours', 'available_days',
            'languages', 'achievements', 'services_offered',
            'is_active', 'sort_order',
        ]
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
            'achievements': forms.Textarea(attrs={'rows': 3}),
            'services_offered': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)

    def save(self, commit=True):
        from django.utils.text import slugify
        instance = super().save(commit=False)
        if not instance.slug:
            base = slugify(instance.name)
            slug = base
            counter = 1
            while TeamMember.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
                slug = f"{base}-{counter}"
                counter += 1
            instance.slug = slug
        if commit:
            instance.save()
        return instance


class MegaSaleForm(forms.ModelForm):
    class Meta:
        model = MegaSale
        fields = [
            'name', 'title', 'slug', 'tagline', 'description',
            'discount_label', 'banner_image', 'highlight_color',
            'featured_products', 'is_active', 'start_date', 'end_date', 'terms',
        ]
        widgets = {
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'terms': forms.Textarea(attrs={'rows': 3}),
            'highlight_color': forms.TextInput(attrs={'type': 'color'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)
        self.fields['featured_products'].queryset = Product.objects.filter(is_available=True).select_related('category')


class DeliveryBoyForm(forms.ModelForm):
    class Meta:
        model = DeliveryBoy
        fields = [
            "name",
            "phone",
            "picture",
            "id_card_cnic",
            "vehicle",
            "license",
            "current_lat",
            "current_lng",
            "is_online",
            "is_active",
        ]
        widgets = {
            "current_lat": forms.NumberInput(attrs={"step": "any", "placeholder": "e.g. 31.5204"}),
            "current_lng": forms.NumberInput(attrs={"step": "any", "placeholder": "e.g. 74.3587"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _add_bootstrap_classes(self)