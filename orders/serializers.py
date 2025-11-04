# serializers.py

from rest_framework import serializers
from .models import Order, OrderItem, ShippingAddress
from products.serializers import ProductVariantSerializer  # if exists


class OrderItemSerializer(serializers.ModelSerializer):
    product_variant = ProductVariantSerializer(read_only=True)
    total_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product_variant', 'product_name', 'color', 'size',
            'price', 'quantity', 'backordered', 'backordered_quantity', 'total_price'
        ]


class ShippingAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        fields = [
            'id', 'first_name', 'last_name', 'address_line1', 'address_line2',
            'city', 'state', 'postal_code', 'country', 'phone'
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = ShippingAddressSerializer(read_only=True)
    is_guest_order = serializers.BooleanField(read_only=True)
    payment_status = serializers.CharField(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'user', 'guest_email', 'order_number', 'status',
            'payment_method', 'payment_reference', 'subtotal', 'shipping_fee',
            'tax', 'total', 'created_at', 'updated_at', 'estimated_delivery',
            'is_guest_order', 'payment_status', 'items', 'shipping_address'
        ]
