from django.urls import path
from . import views

urlpatterns = [
    # Autentykacja
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),

    # CRUD operacje
    path('', views.user_list, name='user-list'),
    path('<int:pk>/', views.user_detail, name='user-detail'),
    path('<int:pk>/update/', views.user_update, name='user-update'),
    path('<int:pk>/delete/', views.user_delete, name='user-delete'),
    path('<int:pk>/change-password/', views.change_password, name='change-password'),
]