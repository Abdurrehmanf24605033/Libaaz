# Data migration: assign existing categories (and thus their products) to segment "gents"
# so they appear in Gents store/home. You can change segment per category in admin.

from django.db import migrations


def set_empty_segment_to_gents(apps, schema_editor):
    Category = apps.get_model("category", "Category")
    Category.objects.filter(segment="").update(segment="gents")


class Migration(migrations.Migration):

    dependencies = [
        ("category", "0005_add_category_segment"),
    ]

    operations = [
        migrations.RunPython(set_empty_segment_to_gents, migrations.RunPython.noop),
    ]
