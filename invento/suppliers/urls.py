from django.urls import path
from .views import supplier_list, supplier_create, supplier_update, supplier_delete

urlpatterns = [
    path('', supplier_list, name='supplier_list'),
    path('add/', supplier_create, name='supplier_create'),
    path('edit/<int:pk>/', supplier_update, name='supplier_update'),
    path('delete/<int:pk>/', supplier_delete, name='supplier_delete'),
]
