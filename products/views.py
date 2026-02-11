from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Q
from .models import Product, ProductImage
from API.models import User
from .serializers import (
    ProductSerializer,
    ProductCreateSerializer,
    ProductUpdateSerializer,
    ProductImageSerializer
)


@api_view(['POST'])
def product_create(request):
    """Dodaj nowy produkt (wymaga user_id w body)"""
    user_id = request.data.get('user_id')

    if not user_id:
        return Response(
            {'error': 'Pole user_id jest wymagane'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'Użytkownik nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = ProductCreateSerializer(data=request.data)
    if serializer.is_valid():
        product = serializer.save(owner=user)
        return Response(
            ProductSerializer(product).data,
            status=status.HTTP_201_CREATED
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def product_list(request):
    """Pobierz wszystkie produkty (z filtrami)"""
    products = Product.objects.select_related('owner').prefetch_related('images').all()

    # Filtry
    category = request.GET.get('category')
    user_id = request.GET.get('user_id')
    search = request.GET.get('search')
    status_filter = request.GET.get('status')

    if category:
        products = products.filter(category=category)

    if user_id:
        products = products.filter(owner_id=user_id)

    if status_filter:
        products = products.filter(status=status_filter)

    if search:
        products = products.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search)
        )

    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def product_detail(request, pk):
    """Pobierz szczegóły produktu (zwiększa licznik wyświetleń)"""
    try:
        product = Product.objects.select_related('owner').prefetch_related('images').get(pk=pk)

        # Zwiększ licznik wyświetleń
        product.views += 1
        product.save(update_fields=['views'])

        serializer = ProductSerializer(product)
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response(
            {'error': 'Produkt nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['PUT', 'PATCH'])
def product_update(request, pk):
    """Aktualizuj produkt"""
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response(
            {'error': 'Produkt nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = ProductUpdateSerializer(product, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(ProductSerializer(product).data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def product_delete(request, pk):
    """Usuń produkt"""
    try:
        product = Product.objects.get(pk=pk)
        product.delete()
        return Response(
            {'message': 'Produkt usunięty'},
            status=status.HTTP_204_NO_CONTENT
        )
    except Product.DoesNotExist:
        return Response(
            {'error': 'Produkt nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
def user_products(request, user_id):
    """Pobierz wszystkie produkty konkretnego użytkownika"""
    try:
        user = User.objects.get(pk=user_id)
        products = Product.objects.filter(owner=user).prefetch_related('images')
        serializer = ProductSerializer(products, many=True)
        return Response({
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'products': serializer.data,
            'total_products': products.count()
        })
    except User.DoesNotExist:
        return Response(
            {'error': 'Użytkownik nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
def add_product_image(request, pk):
    """Dodaj zdjęcie do produktu"""
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response(
            {'error': 'Produkt nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )

    image_url = request.data.get('image_url')
    is_primary = request.data.get('is_primary', False)

    if not image_url:
        return Response(
            {'error': 'Pole image_url jest wymagane'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Jeśli to ma być główne zdjęcie, usuń flagę z innych
    if is_primary:
        ProductImage.objects.filter(product=product).update(is_primary=False)

    image = ProductImage.objects.create(
        product=product,
        image_url=image_url,
        is_primary=is_primary
    )

    return Response(
        ProductImageSerializer(image).data,
        status=status.HTTP_201_CREATED
    )


@api_view(['DELETE'])
def delete_product_image(request, pk, image_id):
    """Usuń zdjęcie produktu"""
    try:
        product = Product.objects.get(pk=pk)
        image = ProductImage.objects.get(pk=image_id, product=product)
        image.delete()
        return Response(
            {'message': 'Zdjęcie usunięte'},
            status=status.HTTP_204_NO_CONTENT
        )
    except Product.DoesNotExist:
        return Response(
            {'error': 'Produkt nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )
    except ProductImage.DoesNotExist:
        return Response(
            {'error': 'Zdjęcie nie znalezione'},
            status=status.HTTP_404_NOT_FOUND
        )