from django.db import migrations, connection


def load_data_from_sql_ceps(apps, schema_editor):
    file = 'addresses/migrations/sql/insert_addresses_ceps.sql'

    with open(file, 'rb') as f:
        with connection.cursor() as cursor:
            cursor.execute(f.read())


class Migration(migrations.Migration):

    dependencies = [
        ('addresses', '0002_load_addres_data'),
    ]

    operations = [
        migrations.RunPython(load_data_from_sql_ceps),
    ]