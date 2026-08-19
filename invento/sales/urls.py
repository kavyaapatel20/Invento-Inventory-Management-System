from django.urls import path
from .views import sales_list, sale_create

urlpatterns = [
    path('', sales_list, name='sales_list'),
    path('add/', sale_create, name='sale_create'),
]
