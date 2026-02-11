from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("dashboard", "0001_deliveryboy"),
        ("orders", "0004_order_address_coords_delivered"),
    ]

    operations = [
        migrations.AddField(
            model_name="order",
            name="assigned_delivery_boy",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="assigned_orders",
                to="dashboard.DeliveryBoy",
            ),
        ),
    ]
