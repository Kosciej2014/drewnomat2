from django.urls import path
from . import views

urlpatterns = [
    # CRUD produktów
    path('', views.product_list, name='product-list'),
    path('create/', views.product_create, name='product-create'),
    path('<int:pk>/', views.product_detail, name='product-detail'),
    path('<int:pk>/update/', views.product_update, name='product-update'),
    path('<int:pk>/delete/', views.product_delete, name='product-delete'),

    # Produkty użytkownika
    path('user/<int:user_id>/', views.user_products, name='user-products'),

    # Zarządzanie zdjęciami
    path('<int:pk>/images/add/', views.add_product_image, name='add-product-image'),
    path('<int:pk>/images/<int:image_id>/delete/', views.delete_product_image, name='delete-product-image'),
]