# Generated manually for HeroSliderProduct model

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("store", "0010_add_perf_indexes"),
    ]

    operations = [
        migrations.CreateModel(
            name="HeroSliderProduct",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("sort_order", models.PositiveIntegerField(default=0)),
                (
                    "discount_percent",
                    models.PositiveIntegerField(
                        blank=True,
                        default=0,
                        help_text="Optional discount % for display (e.g. 50 for 50% OFF)",
                    ),
                ),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "product",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="store.product"),
                ),
            ],
            options={
                "ordering": ("sort_order", "id"),
                "verbose_name": "hero slider product",
                "verbose_name_plural": "hero slider products",
            },
        ),
    ]
