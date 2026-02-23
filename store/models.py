from django.db import models
from django.conf import settings
from category.models import Category
from django.urls import reverse
from django.db.models import Avg, Count


# Product & catalog models

class Product(models.Model):
    product_name    = models.CharField(max_length=200, unique=True)
    slug            = models.SlugField(max_length=200, unique=True)
    description     = models.TextField(max_length=500, blank=True)
    price           = models.IntegerField()
    images          = models.ImageField(upload_to='photos/products')
    stock           = models.IntegerField()
    low_stock_threshold = models.PositiveIntegerField(
        default=5,
        blank=True,
        help_text="Alert when stock falls at or below this value.",
    )
    is_available    = models.BooleanField(default=True)
    category        = models.ForeignKey(Category, on_delete=models.CASCADE)
    created_date    = models.DateTimeField(auto_now_add=True)
    modified_date   = models.DateTimeField(auto_now=True)

    def get_url(self):
        return reverse('product_detail', args=[self.category.slug, self.slug])

    class Meta:
        indexes = [
            models.Index(fields=["category", "is_available"], name="product_cat_avail_idx"),
            models.Index(fields=["is_available"], name="product_available_idx"),
        ]

    class Meta:
        indexes = [
            models.Index(fields=["category", "is_available"]),
            models.Index(fields=["is_available"]),
            models.Index(fields=["created_date"]),
        ]

    def __str__(self):
        return self.product_name

    def averageReview(self):
        reviews = ReviewRating.objects.filter(product=self, status=True).aggregate(average=Avg('rating'))
        avg = 0
        if reviews['average'] is not None:
            avg = float(reviews['average'])
        return avg

    def countReview(self):
        reviews = ReviewRating.objects.filter(product=self, status=True).aggregate(count=Count('id'))
        count = 0
        if reviews['count'] is not None:
            count = int(reviews['count'])
        return count

class VariationManager(models.Manager):
    def colors(self):
        return super(VariationManager, self).filter(variation_category='color', is_active=True)

    def sizes(self):
        return super(VariationManager, self).filter(variation_category='size', is_active=True)

variation_category_choice = (
    ('color', 'color'),
    ('size', 'size'),
)

class Variation(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variation_category = models.CharField(max_length=100, choices=variation_category_choice)
    variation_value     = models.CharField(max_length=100)
    is_active           = models.BooleanField(default=True)
    created_date        = models.DateTimeField(auto_now=True)

    objects = VariationManager()

    def __str__(self):
        return self.variation_value


class ReviewRating(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    subject = models.CharField(max_length=100, blank=True)
    review = models.TextField(max_length=500, blank=True)
    rating = models.FloatField()
    ip = models.CharField(max_length=20, blank=True)
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["product", "status"]),
            models.Index(fields=["status", "created_at"]),
        ]

    def __str__(self):
        return self.subject


class ProductGallery(models.Model):
    product = models.ForeignKey(Product, default=None, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='store/products', max_length=255)

    def __str__(self):
        return self.product.product_name

    class Meta:
        verbose_name = 'productgallery'
        verbose_name_plural = 'product gallery'


class Wishlist(models.Model):
    """Wishlist: per-user or per-guest (session_key)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=100, blank=True, default='')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'product'], condition=models.Q(user__isnull=False), name='wishlist_user_product'),
            models.UniqueConstraint(fields=['session_key', 'product'], condition=models.Q(session_key__gt=''), name='wishlist_session_product'),
        ]
        verbose_name = 'wishlist'
        verbose_name_plural = 'wishlists'

    def __str__(self):
        return f"{self.user_id or self.session_key} - {self.product.product_name}"


class Deal(models.Model):
    """
    Home page / marketing deals.
    Admin can configure seasonal / gender-based deals that are shown on the homepage.
    """

    DEAL_TYPE_CHOICES = (
        ("men", "Men"),
        ("women", "Women"),
        ("seasonal", "Seasonal"),
    )

    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=150, unique=True)
    deal_type = models.CharField(max_length=20, choices=DEAL_TYPE_CHOICES, default="seasonal")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    headline = models.CharField(max_length=150, blank=True)
    badge_text = models.CharField(max_length=50, blank=True)
    description = models.TextField(max_length=500, blank=True)
    discount_percent = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return self.title

    def current_price(self):
        if self.product and self.discount_percent:
            return max(self.product.price - (self.product.price * self.discount_percent / 100), 0)
        return self.product.price if self.product else 0


class HeroSliderProduct(models.Model):
    """
    Products to display in the homepage hero section slider.
    Admin adds products (typically bestsellers) in desired order.
    """
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    sort_order = models.PositiveIntegerField(default=0)
    discount_percent = models.PositiveIntegerField(
        default=0, blank=True,
        help_text="Optional discount % for display (e.g. 50 for 50% OFF)"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("sort_order", "id")
        verbose_name = "hero slider product"
        verbose_name_plural = "hero slider products"

    def __str__(self):
        return f"{self.product.product_name} (order {self.sort_order})"

    def sale_price(self):
        """Return price after discount if discount_percent > 0."""
        if self.discount_percent and self.discount_percent > 0:
            return int(max(0, self.product.price - (self.product.price * self.discount_percent / 100)))
        return self.product.price

    def original_price(self):
        """Original price for display when discounted."""
        return self.product.price


class Compare(models.Model):
    """Compare: per-user or per-guest (session_key)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=100, blank=True, default='')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'product'], condition=models.Q(user__isnull=False), name='compare_user_product'),
            models.UniqueConstraint(fields=['session_key', 'product'], condition=models.Q(session_key__gt=''), name='compare_session_product'),
        ]
        verbose_name = "compare"
        verbose_name_plural = "compare"

    def __str__(self):
        return f"{self.user_id or self.session_key} - {self.product.product_name}"
