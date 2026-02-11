# Deployment Guide - Libaaz E-Commerce Platform

## Quick Start

### Option 1: Docker (Recommended)

```bash
# 1. Clone repository
git clone <your-repo-url>
cd Libaaz

# 2. Copy and configure environment
cp .env-sample .env
# Edit .env with your settings

# 3. Build and run
docker-compose up --build

# 4. Run migrations
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
docker-compose exec web python manage.py collectstatic --noinput

# 5. Access at http://localhost:8000
```

### Option 2: Manual Deployment

#### Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3-pip python3-venv postgresql nginx -y
```

#### Step 2: Database Setup

```bash
# Create PostgreSQL database
sudo -u postgres psql
CREATE DATABASE libaaz;
CREATE USER libaaz WITH PASSWORD 'your-secure-password';
GRANT ALL PRIVILEGES ON DATABASE libaaz TO libaaz;
\q
```

#### Step 3: Application Setup

```bash
# Clone repository
git clone <your-repo-url>
cd Libaaz

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env-sample .env
nano .env  # Edit with your settings
```

#### Step 4: Django Configuration

```bash
# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput
```

#### Step 5: Gunicorn Setup

Create `/etc/systemd/system/libaaz.service`:

```ini
[Unit]
Description=Libaaz Gunicorn daemon
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/Libaaz
ExecStart=/path/to/Libaaz/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/path/to/Libaaz/libaaz.sock \
    libaaz.wsgi:application

[Install]
WantedBy=multi-user.target
```

Start service:
```bash
sudo systemctl start libaaz
sudo systemctl enable libaaz
```

#### Step 6: Nginx Configuration

Create `/etc/nginx/sites-available/libaaz`:

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location /static/ {
        alias /path/to/Libaaz/staticfiles/;
    }

    location /media/ {
        alias /path/to/Libaaz/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/path/to/Libaaz/libaaz.sock;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/libaaz /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### Step 7: SSL Certificate (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

## Environment Variables

Required variables in `.env`:

```env
SECRET_KEY=your-very-secure-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
RDS_DB_NAME=libaaz
RDS_USERNAME=libaaz
RDS_PASSWORD=your-secure-password
RDS_HOSTNAME=localhost
RDS_PORT=5432

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
EMAIL_USE_TLS=True

# Stripe
STRIPE_PUBLIC_KEY=pk_live_...
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

## Post-Deployment Checklist

- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Set up PostgreSQL database
- [ ] Configure email settings
- [ ] Set up Stripe (production keys)
- [ ] Run migrations
- [ ] Create admin user
- [ ] Collect static files
- [ ] Configure Nginx
- [ ] Set up SSL certificate
- [ ] Test payment flow
- [ ] Test email sending
- [ ] Set up backups
- [ ] Configure monitoring

## Monitoring

### Logs

```bash
# Application logs
sudo journalctl -u libaaz -f

# Nginx logs
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log
```

### Health Check

```bash
curl http://yourdomain.com/api/health/
```

## Backup

```bash
# Database backup
pg_dump -U libaaz libaaz > backup_$(date +%Y%m%d).sql

# Media files backup
tar -czf media_backup_$(date +%Y%m%d).tar.gz media/
```

## Updates

```bash
# Pull latest changes
git pull origin main

# Activate venv
source venv/bin/activate

# Install new dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Restart service
sudo systemctl restart libaaz
```

## Troubleshooting

### Database Connection Issues
- Check PostgreSQL is running: `sudo systemctl status postgresql`
- Verify credentials in `.env`
- Check firewall rules

### Static Files Not Loading
- Run `python manage.py collectstatic --noinput`
- Check Nginx configuration
- Verify file permissions

### 500 Errors
- Check logs: `sudo journalctl -u libaaz -n 50`
- Verify DEBUG=False in production
- Check database migrations

### Email Not Sending
- Verify SMTP credentials
- Check firewall allows port 587
- Test with `python manage.py shell` and send test email

## Support

For issues, check:
1. Application logs
2. Nginx error logs
3. Django debug toolbar (if DEBUG=True)
4. Browser console for frontend issues
