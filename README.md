# Libaaz - Complete E-Commerce Platform

A full-featured, production-ready Django e-commerce website with a beautiful custom admin dashboard (NO Django admin), REST APIs, payment integration, and modern UI.

**New to the project or Django?** See **[docs/PROJECT_GUIDE.md](docs/PROJECT_GUIDE.md)** for concepts (request, response, views, models, `return`), workflow, and tech stack. See **[docs/FILE_INDEX.md](docs/FILE_INDEX.md)** for a file-by-file explanation of the codebase.

## 🚀 Features

### Core Features
- ✅ **Custom User Model** with roles (Customer, Seller, Admin)
- ✅ **Product Management** with categories, variations, multiple images
- ✅ **Shopping Cart** (Session + Database based)
- ✅ **Wishlist** functionality
- ✅ **Order Management** with status tracking
- ✅ **Payment Integration** (Stripe)
- ✅ **Email Notifications** (Registration, Orders, Password Reset)
- ✅ **PDF Invoice Generation**
- ✅ **REST APIs** with JWT authentication
- ✅ **Beautiful Custom Admin Dashboard** (NO Django admin)
- ✅ **Analytics & Charts** (Chart.js)
- ✅ **Search & Filtering**
- ✅ **Product Reviews & Ratings**

### Admin Dashboard Features
- 📊 Sales analytics with charts
- 📦 Order management with filtering
- 👥 User management
- 🛍️ Product CRUD operations
- 📈 Real-time statistics
- 🎨 Modern, animated UI

## 🛠️ Tech Stack

- **Backend**: Django 4.2.7
- **Database**: PostgreSQL (SQLite for dev)
- **API**: Django REST Framework + JWT
- **Frontend**: EVARA Template (Modern CSS/JS)
- **Charts**: Chart.js
- **Payments**: Stripe
- **PDF**: ReportLab
- **Deployment**: Docker + Gunicorn + Nginx

## 📦 Installation

### Prerequisites
- Python 3.11+
- PostgreSQL (or SQLite for development)
- pip

### Local Development

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd Libaaz
```

2. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env-sample .env
# Edit .env with your settings
```

Required environment variables:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
EMAIL_USE_TLS=True
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

5. **Run migrations**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Create superuser (Admin)**
```bash
python manage.py createsuperuser
# When prompted, set role to 'admin' in Django shell:
# python manage.py shell
# >>> from accounts.models import Account
# >>> user = Account.objects.get(email='your-email@example.com')
# >>> user.role = Account.Role.ADMIN
# >>> user.is_active = True
# >>> user.save()
```

7. **Collect static files**
```bash
python manage.py collectstatic
```

8. **Run development server**
```bash
python manage.py runserver
```

Visit `http://localhost:8000`

### Docker Deployment

1. **Build and run with Docker Compose**
```bash
docker-compose up --build
```

2. **Run migrations**
```bash
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
docker-compose exec web python manage.py collectstatic --noinput
```

## 🌐 API Endpoints

### Authentication
- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - Login (get JWT tokens)
- `POST /api/auth/token/refresh/` - Refresh JWT token

### Products
- `GET /api/products/` - List products (with pagination, search, filters)
- `GET /api/products/featured/` - Featured products
- `GET /api/products/<id>/` - Product details

### Health Check
- `GET /api/health/` - API health check

## 🔐 Admin Dashboard

Access the custom admin dashboard at `/dashboard/` (admin role required).

**Features:**
- Sales analytics with interactive charts
- Order management with status filtering
- Product management (CRUD)
- User management
- Real-time statistics

## 📁 Project Structure

```
Libaaz/
├── accounts/          # User authentication & profiles
├── api/              # REST API endpoints
├── carts/            # Shopping cart (legacy)
├── cart/             # Cart compatibility layer
├── category/         # Product categories
├── core/             # Core utilities (PDF generation, etc.)
├── dashboard/        # Custom admin dashboard
├── libaaz/           # Project settings
├── orders/           # Order management
├── payments/         # Payment integration (Stripe)
├── store/            # Product models & views
├── templates/        # HTML templates
└── static/           # Static files (CSS, JS, images)
```

## 🔒 Security Features

- CSRF protection enabled
- XSS protection
- SQL injection protection (Django ORM)
- Rate limiting (django-ratelimit)
- Secure password hashing
- JWT token authentication
- Session timeout

## 📧 Email Configuration

Configure email settings in `.env`:
- Gmail: Use App Password
- SMTP: Standard SMTP settings
- Templates: Located in `templates/accounts/` and `templates/orders/`

## 💳 Payment Setup

1. Create Stripe account
2. Get API keys from Stripe Dashboard
3. Add to `.env`:
   - `STRIPE_PUBLIC_KEY`
   - `STRIPE_SECRET_KEY`
   - `STRIPE_WEBHOOK_SECRET` (for webhooks)

## 🚀 Production Deployment

### Using Docker

1. **Update environment variables** in `docker-compose.yml`
2. **Set DEBUG=False** in settings
3. **Configure ALLOWED_HOSTS**
4. **Run migrations**
5. **Collect static files**
6. **Set up Nginx** (reverse proxy)

### Manual Deployment

1. **Install dependencies**
```bash
pip install -r requirements.txt
```

2. **Configure PostgreSQL**
```bash
# Update DATABASES in settings.py
```

3. **Run migrations**
```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

4. **Run with Gunicorn**
```bash
gunicorn libaaz.wsgi:application --bind 0.0.0.0:8000
```

5. **Set up Nginx** (recommended)
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location /static/ {
        alias /path/to/Libaaz/staticfiles/;
    }

    location /media/ {
        alias /path/to/Libaaz/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📝 Creating Admin User

After creating superuser, set role to admin:

```python
python manage.py shell
>>> from accounts.models import Account
>>> user = Account.objects.get(email='admin@example.com')
>>> user.role = Account.Role.ADMIN
>>> user.is_active = True
>>> user.save()
```

## 🧪 Testing

```bash
# Run tests
python manage.py test

# Run specific app tests
python manage.py test accounts
python manage.py test store
```

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For support, email support@libaaz.com or create an issue in the repository.

## 🎯 Roadmap

- [ ] Multi-vendor support
- [ ] Advanced analytics
- [ ] Mobile app API
- [ ] Real-time notifications
- [ ] Advanced search (Elasticsearch)
- [ ] Multi-language support

---

**Built with ❤️ using Django**
