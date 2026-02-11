# Guest wishlist/compare via session_key (X-Cart-Id)

from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):

    dependencies = [
        ('store', '0008_merge_20260201_1725'),
    ]

    operations = [
        migrations.AlterUniqueTogether(name='wishlist', unique_together=set()),
        migrations.AddField(
            model_name='wishlist',
            name='session_key',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AlterField(
            model_name='wishlist',
            name='user',
            field=models.ForeignKey(blank=True, null=True, on_delete=models.CASCADE, to='accounts.account'),
        ),
        migrations.AddConstraint(
            model_name='wishlist',
            constraint=models.UniqueConstraint(
                condition=Q(user__isnull=False),
                fields=('user', 'product'),
                name='wishlist_user_product',
            ),
        ),
        migrations.AddConstraint(
            model_name='wishlist',
            constraint=models.UniqueConstraint(
                condition=Q(session_key__gt=''),
                fields=('session_key', 'product'),
                name='wishlist_session_product',
            ),
        ),
        migrations.AlterUniqueTogether(name='compare', unique_together=set()),
        migrations.AddField(
            model_name='compare',
            name='session_key',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AlterField(
            model_name='compare',
            name='user',
            field=models.ForeignKey(blank=True, null=True, on_delete=models.CASCADE, to='accounts.account'),
        ),
        migrations.AddConstraint(
            model_name='compare',
            constraint=models.UniqueConstraint(
                condition=Q(user__isnull=False),
                fields=('user', 'product'),
                name='compare_user_product',
            ),
        ),
        migrations.AddConstraint(
            model_name='compare',
            constraint=models.UniqueConstraint(
                condition=Q(session_key__gt=''),
                fields=('session_key', 'product'),
                name='compare_session_product',
            ),
        ),
    ]
