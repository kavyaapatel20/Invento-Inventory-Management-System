from django.urls import path
from .views import product_list, product_create, product_detail, product_update, product_delete

urlpatterns = [
    path('', product_list, name='product_list'),
    path('add/', product_create, name='product_create'),
    path('view/<int:pk>/', product_detail, name='product_detail'),
    path('edit/<int:pk>/', product_update, name='product_update'),
    path('delete/<int:pk>/', product_delete, name='product_delete'),
]
