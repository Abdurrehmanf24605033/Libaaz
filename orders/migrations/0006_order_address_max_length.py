from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0005_order_assigned_delivery_boy"),
    ]

    operations = [
        migrations.AlterField(
            model_name="order",
            name="address_line_1",
            field=models.CharField(max_length=255),
        ),
        migrations.AlterField(
            model_name="order",
            name="address_line_2",
            field=models.CharField(blank=True, max_length=255),
        ),
    ]
