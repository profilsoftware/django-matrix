from django.db import migrations, models

import django_matrix.fields


class Migration(migrations.Migration):
    initial = True

    dependencies: list = []

    operations = [
        migrations.CreateModel(
            name="Sheet",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=255)),
                (
                    "grid",
                    django_matrix.fields.MatrixField(
                        cell_input_type="number",
                        default=list,
                        initial_cols=3,
                        initial_rows=2,
                        max_cols=10,
                        max_rows=10,
                        min_cols=1,
                        min_rows=1,
                    ),
                ),
            ],
        ),
    ]
