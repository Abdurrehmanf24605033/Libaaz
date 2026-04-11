"""
Pre-warm the admin dashboard cache so the first request does not block on heavy queries.

Run periodically (e.g. every 30–60 minutes via cron) or after server start:

    python manage.py warm_dashboard_cache

This hits the cached dashboard endpoints so stats are computed and stored before users visit.

Cron example (every 30 minutes):

    */30 * * * * cd /path/to/project && python manage.py warm_dashboard_cache
"""
from django.core.management.base import BaseCommand
from django.test import Client


class Command(BaseCommand):
    help = "Pre-warm dashboard cache by requesting cached pages."

    def handle(self, *args, **options):
        client = Client()
        urls = [
            "/dashboard/",
            "/dashboard/dashboard/green/",
            "/dashboard/dashboard/products/",
            "/dashboard/dashboard/categories/",
            "/dashboard/dashboard/orders/",
            "/dashboard/analytics/data/",
            "/dashboard/users/",
            "/dashboard/reviews/",
            "/dashboard/reports/sales/",
            "/dashboard/reports/orders/",
            "/dashboard/products/",
        ]
        warmed = 0
        for url in urls:
            try:
                resp = client.get(url, follow=True)
                if resp.status_code in (200, 302):
                    warmed += 1
                    self.stdout.write(f"  {url} -> {resp.status_code}")
                else:
                    self.stdout.write(self.style.WARNING(f"  {url} -> {resp.status_code}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"  {url} -> {e}"))
        self.stdout.write(
            self.style.SUCCESS(f"Warmed {warmed}/{len(urls)} dashboard caches.")
        )
