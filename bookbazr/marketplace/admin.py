from django.contrib import admin
from .models import Book

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "price", "status", "created_at")
    list_filter = ("is_approved", "status", "condition")
    search_fields = ("title", "author", "user__username")

    actions = ["approve_books"]

    def approve_books(self, request, queryset):
        queryset.update(is_approved=True)

    approve_books.short_description = "Approve selected books"
