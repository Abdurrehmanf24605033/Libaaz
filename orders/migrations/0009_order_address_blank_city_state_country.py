# Generated manually - allow blank city, state, country for simplified checkout

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0008_allow_guest_payment_orderproduct'),
    ]

    operations = [
        migrations.AlterField(
            model_name='order',
            name='city',
            field=models.CharField(blank=True, default='', max_length=50),
        ),
        migrations.AlterField(
            model_name='order',
            name='state',
            field=models.CharField(blank=True, default='', max_length=50),
        ),
        migrations.AlterField(
            model_name='order',
            name='country',
            field=models.CharField(blank=True, default='', max_length=50),
        ),
    ]
