# urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrderViewSet, OrderItemViewSet, ShippingAddressViewSet

router = DefaultRouter()
router.register(r'orders', OrderViewSet)
router.register(r'order-items', OrderItemViewSet)
router.register(r'shipping-addresses', ShippingAddressViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
]
