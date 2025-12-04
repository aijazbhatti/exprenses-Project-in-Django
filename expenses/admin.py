from django.contrib import admin

from .models import Category, Transaction


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "is_income")
    list_filter = ("is_income",)
    search_fields = ("name",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("description", "user", "amount", "is_income", "date", "category")
    list_filter = ("is_income", "date", "category")
    search_fields = ("description",)


