from django.db import migrations

def seed(apps, schema_editor):
    Restaurant = apps.get_model('booking', 'Restaurant')
    Table = apps.get_model('booking', 'Table')
    restaurant, _ = Restaurant.objects.get_or_create(name='Beach Club')
    for number in range(1, 9):
        Table.objects.get_or_create(restaurant=restaurant, number=number)

class Migration(migrations.Migration):
    dependencies = [('booking', '0001_initial')]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
