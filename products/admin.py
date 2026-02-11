from django.contrib import admin
from .models import Product, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image_url', 'is_primary']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'owner', 'category', 'price', 'quantity', 'status', 'views', 'created_at']
    list_filter = ['category', 'status', 'is_available', 'created_at']
    search_fields = ['title', 'description', 'owner__username', 'owner__email']
    ordering = ['-created_at']
    inlines = [ProductImageInline]

    fieldsets = (
        ('Podstawowe informacje', {
            'fields': ('owner', 'title', 'description', 'category')
        }),
        ('Cena i dostępność', {
            'fields': ('price', 'quantity', 'unit', 'status', 'is_available')
        }),
        ('Lokalizacja', {
            'fields': ('location',)
        }),
        ('Statystyki', {
            'fields': ('views',)
        }),
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'is_primary', 'created_at']
    list_filter = ['is_primary', 'created_at']
    search_fields = ['product__title']