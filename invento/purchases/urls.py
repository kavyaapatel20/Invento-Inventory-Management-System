from django.urls import path
from .views import purchase_list, purchase_create

urlpatterns = [
    path('', purchase_list, name='purchase_list'),
    path('add/', purchase_create, name='purchase_create'),
]
