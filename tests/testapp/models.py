from django.db import models

from django_matrix import MatrixField


class Sheet(models.Model):
    name = models.CharField(max_length=255)
    grid = MatrixField(
        cell_input_type="number",
        initial_rows=2,
        initial_cols=3,
        min_rows=1,
        max_rows=10,
        min_cols=1,
        max_cols=10,
        default=list,
    )

    def __str__(self) -> str:
        return self.name
