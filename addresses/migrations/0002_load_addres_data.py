from django.db import migrations, connection


def load_data_from_sql_states(apps, schema_editor):
    file = 'addresses/migrations/sql/insert_addresses_states.sql'

    with open(file, 'rb') as f:
        with connection.cursor() as cursor:
            cursor.execute(f.read())


def load_data_from_sql_cities(apps, schema_editor):
    file = 'addresses/migrations/sql/insert_addresses_cities.sql'

    with open(file, 'rb') as f:
        with connection.cursor() as cursor:
            cursor.execute(f.read())


def load_data_from_sql_ceps(apps, schema_editor):
    file = 'addresses/migrations/sql/insert_addresses_ceps.sql'

    with open(file, 'rb') as f:
        sql = f.read()

    if sql.strip():
        with connection.cursor() as cursor:
            cursor.execute(sql)


class Migration(migrations.Migration):

    dependencies = [
        ('addresses', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(load_data_from_sql_states),
        migrations.RunPython(load_data_from_sql_cities),
        migrations.RunPython(load_data_from_sql_ceps),
    ]