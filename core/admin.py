from django.contrib import admin

from .models import IDRequest, Resident


@admin.register(Resident)
class ResidentAdmin(admin.ModelAdmin):
    list_display = (
        "last_name",
        "first_name",
        "middle_name",
        "suffix",
        "birthdate",
        "created_at",
    )
    search_fields = ("last_name", "first_name", "middle_name", "suffix")
    ordering = ("last_name", "first_name")


@admin.register(IDRequest)
class IDRequestAdmin(admin.ModelAdmin):
    list_display = (
        "request_code",
        "resident",
        "status",
        "submitted_at",
        "updated_at",
    )
    search_fields = ("request_code", "resident__last_name", "resident__first_name")
    list_filter = ("status", "submitted_at")
    ordering = ("-submitted_at",)

