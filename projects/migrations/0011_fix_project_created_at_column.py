from django.db import migrations


def rename_column(apps, schema_editor, old_name, new_name):
    table_name = "projects_project"
    connection = schema_editor.connection

    with connection.cursor() as cursor:
        if table_name not in connection.introspection.table_names(cursor):
            raise RuntimeError(f"Expected database table {table_name!r} was not found.")

        columns = {
            column.name
            for column in connection.introspection.get_table_description(cursor, table_name)
        }

    if new_name in columns and old_name not in columns:
        return
    if old_name not in columns or new_name in columns:
        raise RuntimeError(
            f"Cannot safely rename {table_name}.{old_name} to {new_name}; "
            f"found columns: {sorted(columns)}"
        )

    schema_editor.execute(
        f"ALTER TABLE {schema_editor.quote_name(table_name)} "
        f"RENAME COLUMN {schema_editor.quote_name(old_name)} "
        f"TO {schema_editor.quote_name(new_name)}"
    )


def forwards(apps, schema_editor):
    rename_column(apps, schema_editor, "create_at", "created_at")


def backwards(apps, schema_editor):
    rename_column(apps, schema_editor, "created_at", "create_at")


class Migration(migrations.Migration):

    dependencies = [
        ("projects", "0010_task_assigned_by_alter_task_assigned_to_and_more"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
