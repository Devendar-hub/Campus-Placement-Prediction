
from django.contrib import admin
from .models import UserRegistrationModel


@admin.action(description="Activate selected student accounts")
def activate_users(modeladmin, request, queryset):
    queryset.update(status="activated")


@admin.action(description="Set selected accounts to waiting")
def deactivate_users(modeladmin, request, queryset):
    queryset.update(status="waiting")


@admin.register(UserRegistrationModel)
class UserRegistrationAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "loginid",
        "email",
        "mobile",
        "city",
        "status",
    )

    search_fields = (
        "name",
        "loginid",
        "email",
        "mobile",
    )

    list_filter = ("status", "city", "state")

    actions = [activate_users, deactivate_users]

    readonly_fields = ("id",)
