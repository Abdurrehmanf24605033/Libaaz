from django.db import models
from django.conf import settings
from category.models import Category
from django.urls import reverse
from django.db.models import Avg, Count


# Product & catalog models

SEASON_CHOICES = (
    ('spring', 'Spring'),
    ('summer', 'Summer'),
    ('autumn', 'Autumn'),
    ('winter', 'Winter'),
)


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
    season          = models.CharField(
        max_length=10,
        choices=SEASON_CHOICES,
        blank=True,
        default='',
        help_text="Season this product belongs to (used in Seasonal Collection on homepage).",
    )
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
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    reviewer_name = models.CharField(max_length=100, blank=True)
    reviewer_email = models.EmailField(blank=True)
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


class TeamMember(models.Model):
    """Team / consultant members shown on the homepage Our Team section."""
    name            = models.CharField(max_length=150)
    slug            = models.SlugField(max_length=180, unique=True)
    role            = models.CharField(max_length=100, help_text="e.g. Fashion Consultant, Style Expert")
    short_bio       = models.CharField(max_length=250, blank=True, help_text="One-line tagline shown on the card")
    bio             = models.TextField(blank=True, help_text="Full biography shown on detail page")
    experience_years = models.PositiveIntegerField(default=0, help_text="Years of experience")
    specialization  = models.CharField(max_length=200, blank=True, help_text="e.g. Men's Formal, Ladies Ethnic")
    photo           = models.ImageField(upload_to='team/', blank=True, null=True)

    # Contact & Location
    address         = models.CharField(max_length=300, blank=True)
    city            = models.CharField(max_length=100, blank=True)
    location        = models.CharField(max_length=200, blank=True, help_text="Area / landmark description")
    phone           = models.CharField(max_length=30, blank=True)
    email           = models.EmailField(blank=True)

    # Social / Messaging
    whatsapp        = models.CharField(max_length=30, blank=True, help_text="WhatsApp number with country code")
    instagram       = models.URLField(blank=True)
    facebook        = models.URLField(blank=True)
    youtube         = models.URLField(blank=True)

    # Availability
    available_hours = models.CharField(max_length=150, blank=True, help_text="e.g. Mon–Sat, 10am–7pm")
    available_days  = models.CharField(max_length=150, blank=True, help_text="e.g. Monday, Wednesday, Friday")

    # Extra highlights
    languages       = models.CharField(max_length=200, blank=True, help_text="e.g. English, Urdu, Punjabi")
    achievements    = models.TextField(blank=True, help_text="Notable achievements / certifications")
    services_offered = models.TextField(blank=True, help_text="List of services this consultant provides")

    is_active       = models.BooleanField(default=True)
    sort_order      = models.PositiveIntegerField(default=0)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('sort_order', 'id')
        verbose_name = 'Team Member'
        verbose_name_plural = 'Team Members'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('team_member_detail', args=[self.slug])


MEGA_SALE_NAME_CHOICES = (
    ('summer_sale',  'Summer Sale'),
    ('winter_sale',  'Winter Sale'),
    ('eid_sale',     'Eid Sale'),
    ('azadi_sale',   'Azadi Sale'),
    ('black_friday', 'Black Friday'),
    ('clearance',    'Clearance Sale'),
    ('custom',       'Custom (see title)'),
)


class MegaSale(models.Model):
    """Mega Sales section on the homepage — admin manages active deals."""
    name            = models.CharField(
        max_length=30,
        choices=MEGA_SALE_NAME_CHOICES,
        default='custom',
        help_text="Predefined sale name or choose Custom and fill the title.",
    )
    title           = models.CharField(max_length=120, help_text="Display title, e.g. 'Summer Sale 2026'")
    slug            = models.SlugField(max_length=150, unique=True)
    tagline         = models.CharField(max_length=250, blank=True, help_text="Short promo line shown under the title")
    description     = models.TextField(blank=True, help_text="Full description of the deal (e.g. Libaaz offers...)")
    discount_label  = models.CharField(max_length=50, blank=True, help_text="e.g. 'Up to 50% OFF'")
    banner_image    = models.ImageField(upload_to='mega_sales/', blank=True, null=True)
    featured_products = models.ManyToManyField(Product, blank=True, related_name='mega_sales',
                                               help_text="Products to showcase in this sale section")
    is_active       = models.BooleanField(default=False, help_text="Only one deal should be active at a time to show on homepage")
    start_date      = models.DateTimeField(null=True, blank=True)
    end_date        = models.DateTimeField(null=True, blank=True, help_text="Deal timer counts down to this date")
    highlight_color = models.CharField(max_length=7, default='#0d2e22',
                                       help_text="Hex accent color for this deal's card (default dark green)")
    terms           = models.TextField(blank=True, help_text="Terms & conditions for this sale")
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)
        verbose_name = 'Mega Sale'
        verbose_name_plural = 'Mega Sales'

    def __str__(self):
        return self.title

    def get_display_name(self):
        if self.name == 'custom':
            return self.title
        return self.get_name_display()
