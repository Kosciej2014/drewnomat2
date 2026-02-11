from rest_framework import serializers
from .models import Product, ProductImage
from API.serializers import UserSerializer


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image_url', 'is_primary', 'created_at']
        read_only_fields = ['id', 'created_at']


class ProductSerializer(serializers.ModelSerializer):
    """Serializer do wyświetlania produktów z informacjami o właścicielu"""
    owner = UserSerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'owner', 'title', 'description', 'category',
            'price', 'quantity', 'unit', 'status', 'is_available',
            'location', 'views', 'images', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'owner', 'views', 'created_at', 'updated_at']


class ProductCreateSerializer(serializers.ModelSerializer):
    """Serializer do tworzenia produktów"""
    images = serializers.ListField(
        child=serializers.URLField(),
        required=False,
        write_only=True,
        help_text="Lista URL-i zdjęć"
    )

    class Meta:
        model = Product
        fields = [
            'title', 'description', 'category', 'price',
            'quantity', 'unit', 'location', 'images'
        ]

    def create(self, validated_data):
        images_data = validated_data.pop('images', [])
        product = Product.objects.create(**validated_data)

        # Dodaj zdjęcia
        for index, image_url in enumerate(images_data):
            ProductImage.objects.create(
                product=product,
                image_url=image_url,
                is_primary=(index == 0)  # Pierwsze zdjęcie jako główne
            )

        return product


class ProductUpdateSerializer(serializers.ModelSerializer):
    """Serializer do aktualizacji produktów"""

    class Meta:
        model = Product
        fields = [
            'title', 'description', 'category', 'price',
            'quantity', 'unit', 'status', 'is_available', 'location'
        ]