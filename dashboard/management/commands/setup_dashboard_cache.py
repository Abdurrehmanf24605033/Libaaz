"""
Create the persistent cache table so the admin dashboard does not hang.
Run once after deploy or when using DatabaseCache for the first time:

    python manage.py setup_dashboard_cache

This runs Django's createcachetable so dashboard (and products list) cache
is stored in the database and survives server restarts.
"""
from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = "Create the persistent cache table (django_cache) so admin dashboard stays fast."

    def handle(self, *args, **options):
        call_command("createcachetable", verbosity=options.get("verbosity", 1))
        self.stdout.write(
            self.style.SUCCESS(
                "Cache table ready. Dashboard and products list stats will use persistent cache."
            )
        )
