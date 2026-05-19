from django.contrib import admin

from tests.testapp.models import Sheet


@admin.register(Sheet)
class SheetAdmin(admin.ModelAdmin):
    list_display = ("name",)
