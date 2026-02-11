#!/bin/bash

# Libaaz E-Commerce Platform - Quick Setup Script

echo "🚀 Setting up Libaaz E-Commerce Platform..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file..."
    cp .env-sample .env
    echo "⚠️  Please edit .env file with your settings!"
fi

# Run migrations
echo "🗄️  Running migrations..."
python manage.py makemigrations
python manage.py migrate

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your settings"
echo "2. Create superuser: python manage.py createsuperuser"
echo "3. Set admin role in Django shell:"
echo "   python manage.py shell"
echo "   >>> from accounts.models import Account"
echo "   >>> user = Account.objects.get(email='your-email@example.com')"
echo "   >>> user.role = Account.Role.ADMIN"
echo "   >>> user.save()"
echo "4. Run server: python manage.py runserver"
echo "5. Access dashboard at: http://localhost:8000/dashboard/"
echo ""
echo "📚 See README.md for full documentation"
