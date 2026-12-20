from django.contrib import admin

from .models import Book, BookRequest


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'subject', 'price', 'condition', 'is_available', 'seller', 'created_at')
    list_filter = ('subject', 'condition', 'is_available')
    search_fields = ('title', 'author', 'seller__username', 'seller__email')
    list_editable = ('is_available',)
    list_select_related = ('seller',)
    date_hierarchy = 'created_at'


@admin.register(BookRequest)
class BookRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'subject', 'user', 'max_price', 'is_fulfilled', 'created_at')
    list_filter = ('subject', 'is_fulfilled')
    search_fields = ('title', 'author', 'user__username', 'user__email')
    list_editable = ('is_fulfilled',)
    list_select_related = ('user',)
    date_hierarchy = 'created_at'
