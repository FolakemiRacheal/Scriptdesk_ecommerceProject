# views.py

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Order, OrderItem, ShippingAddress
from .serializers import (
    OrderSerializer,
    OrderItemSerializer,
    ShippingAddressSerializer,
)


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-created_at')
    serializer_class = OrderSerializer

    def get_queryset(self):
        """Return orders belonging to the current user or guest."""
        user = self.request.user
        if user.is_authenticated:
            return Order.objects.filter(user=user).order_by('-created_at')
        guest_email = self.request.query_params.get('guest_email')
        if guest_email:
            return Order.objects.filter(guest_email=guest_email).order_by('-created_at')
        return Order.objects.none()

    def perform_create(self, serializer):
        """Automatically assign the logged-in user if available."""
        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(user=user)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Custom endpoint to update order status (admin or staff)."""
        order = self.get_object()
        new_status = request.data.get('status')
        if new_status not in dict(Order.Status.choices):
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = new_status
        order.save()
        return Response(OrderSerializer(order).data)


class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer

    def get_queryset(self):
        """Filter items by order ID."""
        order_id = self.request.query_params.get('order_id')
        if order_id:
            return OrderItem.objects.filter(order_id=order_id)
        return OrderItem.objects.all()


class ShippingAddressViewSet(viewsets.ModelViewSet):
    queryset = ShippingAddress.objects.all()
    serializer_class = ShippingAddressSerializer

    def get_queryset(self):
        """Filter address by order ID."""
        order_id = self.request.query_params.get('order_id')
        if order_id:
            return ShippingAddress.objects.filter(order_id=order_id)
        return ShippingAddress.objects.all()

