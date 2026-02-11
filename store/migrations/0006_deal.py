# Generated manually for Deal model

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("store", "0005_wishlist"),
    ]

    operations = [
        migrations.CreateModel(
            name="Deal",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=120)),
                ("slug", models.SlugField(max_length=150, unique=True)),
                (
                    "deal_type",
                    models.CharField(
                        choices=[("men", "Men"), ("women", "Women"), ("seasonal", "Seasonal")],
                        default="seasonal",
                        max_length=20,
                    ),
                ),
                ("headline", models.CharField(blank=True, max_length=150)),
                ("badge_text", models.CharField(blank=True, max_length=50)),
                ("description", models.TextField(blank=True, max_length=500)),
                ("discount_percent", models.PositiveIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
                ("start_date", models.DateField(blank=True, null=True)),
                ("end_date", models.DateField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "product",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="store.product",
                    ),
                ),
            ],
            options={
                "ordering": ("-created_at",),
            },
        ),
    ]

