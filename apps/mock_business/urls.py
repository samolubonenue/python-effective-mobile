from django.urls import path
from .views import ProductsView, OrdersView, ShopsView

urlpatterns = [
    path('products/', ProductsView.as_view(), name='products-list'),
    path('products/<int:pk>/', ProductsView.as_view(), name='products-detail'),
    path('orders/', OrdersView.as_view(), name='orders-list'),
    path('orders/<int:pk>/', OrdersView.as_view(), name='orders-detail'),
    path('shops/', ShopsView.as_view(), name='shops-list'),
    path('shops/<int:pk>/', ShopsView.as_view(), name='shops-detail'),
]
