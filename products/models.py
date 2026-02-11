from django.db import models
from API.models import User


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('wood', 'Drewno'),
        ('boards', 'Deski'),
        ('bars', 'Belki'),
        ('accessories', 'Akcesoria'),
        ('others', 'Inne'),
    ]

    STATUS_CHOICES = [
        ('active', 'Aktywny'),
        ('sold', 'Sprzedany'),
        ('inactive', 'Nieaktywny'),
    ]

    # Relacja do użytkownika (właściciel produktu)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')

    # Podstawowe informacje
    title = models.CharField(max_length=255, verbose_name='Tytuł')
    description = models.TextField(verbose_name='Opis')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='inne')

    # Cena i dostępność
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Cena')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Ilość')
    unit = models.CharField(max_length=50, default='szt', verbose_name='Jednostka')  # szt, m3, m2, kg

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    is_available = models.BooleanField(default=True, verbose_name='Dostępny')

    # Lokalizacja
    location = models.CharField(max_length=255, blank=True, verbose_name='Lokalizacja')

    # Metadane
    views = models.PositiveIntegerField(default=0, verbose_name='Wyświetlenia')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products'
        ordering = ['-created_at']
        verbose_name = 'Produkt'
        verbose_name_plural = 'Produkty'

    def __str__(self):
        return f"{self.title} - {self.owner.username}"


class ProductImage(models.Model):
    """Zdjęcia produktów (możliwość wielu zdjęć na produkt)"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image_url = models.URLField(max_length=500, verbose_name='URL zdjęcia')
    is_primary = models.BooleanField(default=False, verbose_name='Główne zdjęcie')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'product_images'
        ordering = ['-is_primary', 'created_at']

    def __str__(self):
        return f"Image for {self.product.title}"
