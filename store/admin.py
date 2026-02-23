from django.contrib import admin
from .models import Product, Variation, ReviewRating, ProductGallery, Wishlist, Compare, Deal, HeroSliderProduct
import admin_thumbnails


@admin_thumbnails.thumbnail("image")
class ProductGalleryInline(admin.TabularInline):
    model = ProductGallery
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "product_name",
        "price",
        "stock",
        "category",
        "category_segment",
        "modified_date",
        "is_available",
    )
    list_filter = ("category__segment", "category", "is_available")
    search_fields = ("product_name", "category__category_name")
    prepopulated_fields = {"slug": ("product_name",)}
    inlines = [ProductGalleryInline]

    @admin.display(description="Segment")
    def category_segment(self, obj):
        if not obj.category:
            return ""
        seg = obj.category.segment
        return seg or "All"

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("category")


@admin.register(Variation)
class VariationAdmin(admin.ModelAdmin):
    list_display = ("product", "variation_category", "variation_value", "is_active")
    list_editable = ("is_active",)
    list_filter = ("product", "variation_category", "variation_value")


@admin.register(ReviewRating)
class ReviewRatingAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "subject", "status", "created_at")
    list_filter = ("status", "rating")
    search_fields = ("subject", "review")


@admin.register(ProductGallery)
class ProductGalleryAdmin(admin.ModelAdmin):
    list_display = ("product", "image")
    list_filter = ("product",)


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ("user_or_session", "product", "product_segment", "created_at")
    list_filter = ("product__category__segment", "created_at")
    search_fields = ("product__product_name", "user__email")
    raw_id_fields = ("user", "product")
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"

    @admin.display(description="User / Session")
    def user_or_session(self, obj):
        if obj.user_id:
            return str(obj.user)
        return f"Guest: {obj.session_key[:16]}..." if obj.session_key else "—"

    @admin.display(description="Segment")
    def product_segment(self, obj):
        if obj.product and obj.product.category:
            return obj.product.category.segment or "All"
        return "—"


@admin.register(Compare)
class CompareAdmin(admin.ModelAdmin):
    list_display = ("user_or_session", "product", "product_segment", "created_at")
    list_filter = ("product__category__segment", "created_at")
    search_fields = ("product__product_name", "user__email")
    raw_id_fields = ("user", "product")
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"

    @admin.display(description="User / Session")
    def user_or_session(self, obj):
        if obj.user_id:
            return str(obj.user)
        return f"Guest: {obj.session_key[:16]}..." if obj.session_key else "—"

    @admin.display(description="Segment")
    def product_segment(self, obj):
        if obj.product and obj.product.category:
            return obj.product.category.segment or "All"
        return "—"


@admin.register(HeroSliderProduct)
class HeroSliderProductAdmin(admin.ModelAdmin):
    list_display = ("product", "sort_order", "discount_percent", "is_active", "created_at")
    list_filter = ("is_active",)
    list_editable = ("sort_order", "discount_percent", "is_active")
    search_fields = ("product__product_name",)
    raw_id_fields = ("product",)
    ordering = ("sort_order", "id")


@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "deal_type",
        "product",
        "deal_segment",
        "discount_percent",
        "is_active",
        "start_date",
        "end_date",
        "created_at",
    )
    list_filter = ("deal_type", "is_active", "product__category__segment")
    search_fields = ("title", "headline")
    list_editable = ("is_active",)
    raw_id_fields = ("product",)
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"
    fieldsets = (
        (None, {"fields": ("title", "slug", "deal_type", "product", "headline", "badge_text")}),
        ("Content", {"fields": ("description",)}),
        ("Pricing", {"fields": ("discount_percent",)}),
        ("Schedule", {"fields": ("start_date", "end_date", "is_active")}),
    )

    @admin.display(description="Product segment")
    def deal_segment(self, obj):
        if obj.product and obj.product.category:
            return obj.product.category.segment or "All"
        return "—"
