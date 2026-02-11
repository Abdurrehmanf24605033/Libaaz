from django.contrib import admin
from .models import Category
from store.models import Product


class ProductInline(admin.TabularInline):
    """Show products in this category when editing a category."""
    model = Product
    extra = 0
    show_change_link = True
    fields = ("product_name", "slug", "price", "stock", "is_available", "modified_date")
    readonly_fields = ("modified_date",)
    verbose_name = "Product"
    verbose_name_plural = "Products in this category"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("category_name", "slug", "segment", "product_count", "description_short")
    list_filter = ("segment",)
    list_editable = ("segment",)
    search_fields = ("category_name", "slug", "description")
    prepopulated_fields = {"slug": ("category_name",)}
    inlines = [ProductInline]
    fieldsets = (
        (None, {"fields": ("category_name", "slug", "segment", "description")}),
        ("Image", {"fields": ("cat_image",)}),
    )

    def product_count(self, obj):
        return obj.product_set.count() if obj.pk else 0

    product_count.short_description = "Products"

    def description_short(self, obj):
        if not obj.description:
            return ""
        return obj.description[:50] + "..." if len(obj.description) > 50 else obj.description

    description_short.short_description = "Description"
