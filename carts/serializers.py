from rest_framework import serializers
from .models import Cart, CartItem
from products.serializers import ProductVariantSerializer  # assume this exists

class CartItemSerializer(serializers.ModelSerializer):
    product_variant = ProductVariantSerializer(read_only=True)

    class Meta:
        model = CartItem
        fields = [
            'id', 
            'product_variant', 
            'quantity', 
            'created_at'
            ]


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    is_guest_cart = serializers.BooleanField(read_only=True)

    class Meta:
        model = Cart
        fields = [
            'id', 
            'user',
            'session_key',
            'is_guest_cart', 
            'created_at', 
            'updated_at', 
            'items'
            ]
