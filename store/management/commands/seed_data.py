"""
Seed products, categories, orders, cart and wishlist for dashboard/widgets.
Run: python manage.py seed_data
Adds categories and products (with placeholder image), then orders, cart items and wishlist for existing users.
"""
import random
from django.core.management.base import BaseCommand
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils.text import slugify
from django.utils import timezone
from datetime import timedelta

# Minimal 1x1 PNG for product placeholder
PNG_1X1 = (
    b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
    b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00'
    b'\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82'
)


class Command(BaseCommand):
    help = 'Seed categories, products, orders, cart and wishlist for dashboard data.'

    def add_arguments(self, parser):
        parser.add_argument('--products', type=int, default=20, help='Number of extra products to create per category')
        parser.add_argument('--orders', type=int, default=30, help='Number of orders to create')
        parser.add_argument('--no-products', action='store_true', help='Skip creating new products/categories, only add orders/cart/wishlist')

    def handle(self, *args, **options):
        from category.models import Category
        from store.models import Product, Wishlist, ReviewRating
        from accounts.models import Account
        from orders.models import Order, OrderProduct, Payment
        from carts.models import Cart, CartItem
        from core.models import Coupon

        n_products = options['products']
        n_orders = options['orders']
        no_products = options['no_products']

        # Ensure 2-3 coupons exist
        coupon_data = [
            ('WELCOME10', Coupon.TYPE_PERCENT, 10, 0, 100),
            ('FLAT50', Coupon.TYPE_FIXED, 50, 500, 50),
            ('SAVE20', Coupon.TYPE_PERCENT, 20, 1000, None),
        ]
        for code, dtype, value, min_pur, limit in coupon_data:
            Coupon.objects.get_or_create(
                code=code,
                defaults={
                    'discount_type': dtype,
                    'value': value,
                    'min_purchase': min_pur or 0,
                    'usage_limit': limit,
                    'is_active': True,
                }
            )
        self.stdout.write('Coupons ensured (WELCOME10, FLAT50, SAVE20).')

        if not no_products:
            # Categories
            cat_data = [
                ('Electronics', 'electronics', 'Gadgets and devices'),
                ('Clothing', 'clothing', 'Apparel and fashion'),
                ('Home', 'home', 'Home and kitchen'),
                ('Sports', 'sports', 'Sports and outdoor'),
                ('Books', 'books', 'Books and media'),
            ]
            categories = []
            for name, slug, desc in cat_data:
                cat, _ = Category.objects.get_or_create(slug=slug, defaults={'category_name': name, 'description': desc})
                categories.append(cat)
                self.stdout.write(f'Category: {cat.category_name}')

            # Products per category
            product_titles = [
                'Wireless Earbuds', 'Smart Watch', 'USB-C Hub', 'Laptop Stand', 'Phone Holder',
                'Cotton T-Shirt', 'Denim Jacket', 'Running Shoes', 'Winter Coat', 'Summer Dress',
                'Desk Lamp', 'Coffee Maker', 'Bluetooth Speaker', 'Storage Box', 'Cushion Set',
                'Yoga Mat', 'Dumbbells', 'Water Bottle', 'Cycling Helmet', 'Resistance Bands',
                'Notebook Set', 'Pen Pack', 'Desk Organizer', 'Reading Lamp', 'Book Stand',
            ]
            created = 0
            for cat in categories:
                for i in range(n_products):
                    idx = (created + i) % len(product_titles)
                    name = f'{product_titles[idx]} {cat.slug}-{created + i}'
                    slug_cand = slugify(name)
                    if Product.objects.filter(slug=slug_cand).exists():
                        slug_cand = f'{slug_cand}-{created + i}'
                    placeholder = SimpleUploadedFile(f'p_{created + i}.png', PNG_1X1, content_type='image/png')
                    Product.objects.get_or_create(
                        slug=slug_cand,
                        defaults={
                            'product_name': name,
                            'description': f'Great {name} for everyone.',
                            'price': random.randint(500, 15000),
                            'stock': random.randint(5, 200),
                            'category': cat,
                            'is_available': True,
                            'images': placeholder,
                        }
                    )
                created += n_products
            self.stdout.write(f'Products ensured (up to {len(categories) * n_products} new).')

        products = list(Product.objects.filter(is_available=True)[:200])
        users = list(Account.objects.filter(role=Account.Role.CUSTOMER)[:50])
        if not users:
            self.stdout.write(self.style.WARNING('No customer users found. Create customers first or use --no-products after creating users.'))
            return
        if not products:
            self.stdout.write(self.style.WARNING('No products found.'))
            return

        # Orders
        statuses = ['New', 'Accepted', 'Completed', 'Cancelled']
        for i in range(n_orders):
            user = random.choice(users)
            order_total = 0
            order_number = f'ORD-{timezone.now().strftime("%Y%m%d")}-{1000 + i}'
            if Order.objects.filter(order_number=order_number).exists():
                order_number = f'ORD-{timezone.now().strftime("%Y%m%d")}-{2000 + i}'
            order = Order.objects.create(
                user=user,
                order_number=order_number,
                first_name=user.first_name or 'First',
                last_name=user.last_name or 'Last',
                phone='+1234567890',
                email=user.email,
                address_line_1='123 Main St',
                address_line_2='',
                country='Country',
                state='State',
                city='City',
                order_note='',
                order_total=0,
                tax=0,
                status=random.choice(statuses),
                is_ordered=True,
            )
            n_items = random.randint(1, 4)
            for _ in range(n_items):
                prod = random.choice(products)
                qty = random.randint(1, 3)
                price = float(prod.price)
                order_total += price * qty
                OrderProduct.objects.create(
                    order=order,
                    user=user,
                    product=prod,
                    quantity=qty,
                    product_price=price,
                    ordered=True,
                )
            order.order_total = order_total
            order.tax = round(order_total * 0.05, 2)
            order.save()
        self.stdout.write(f'Created {n_orders} orders.')

        # Cart items (for some users)
        for user in users[:15]:
            cart, _ = Cart.objects.get_or_create(cart_id=f'seed_{user.id}', defaults={})
            for _ in range(random.randint(0, 3)):
                prod = random.choice(products)
                CartItem.objects.get_or_create(
                    user=user,
                    product=prod,
                    cart=cart,
                    defaults={'quantity': random.randint(1, 2), 'is_active': True}
                )
        self.stdout.write('Cart items added.')

        # Wishlist
        for user in users[:20]:
            for _ in range(random.randint(1, 5)):
                prod = random.choice(products)
                Wishlist.objects.get_or_create(user=user, product=prod)
        self.stdout.write('Wishlist items added.')

        # Some reviews for rating display
        for prod in products[:30]:
            for u in random.sample(users, min(3, len(users))):
                ReviewRating.objects.get_or_create(
                    user=u,
                    product=prod,
                    defaults={
                        'subject': 'Great product',
                        'review': 'Very good quality.',
                        'rating': random.choice([3.0, 4.0, 4.5, 5.0]),
                        'status': True,
                    }
                )
        self.stdout.write(self.style.SUCCESS('Seed completed.'))
