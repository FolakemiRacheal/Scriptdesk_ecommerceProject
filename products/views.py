from django.shortcuts import render

# Create your views here.
from django.db.models import Prefetch
from django_filters import rest_framework as filters
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Category, Product, SubCategory
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    SubCategorySerializer,
)


class ProductFilter(filters.FilterSet):
    category = filters.CharFilter(field_name="category__slug", lookup_expr="iexact")
    subcategory = filters.CharFilter(
        field_name="subcategory__slug",
        lookup_expr="iexact",
    )
    price_min = filters.NumberFilter(field_name="base_price", lookup_expr="gte")
    price_max = filters.NumberFilter(field_name="base_price", lookup_expr="lte")

    class Meta:
        model = Product
        fields = ["category", "subcategory", "price_min", "price_max"]


@extend_schema(tags=["Prodcut - API endpoint"])
class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.filter(is_active=True).select_related(
        "category",
        "subcategory",
    )
    serializer_class = ProductSerializer
    lookup_field = "slug"
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_class = ProductFilter
    ordering_fields = ["base_price", "sold_count", "created_at"]
    search_fields = ["name", "description"]

    @action(detail=False, methods=["get"])
    def bestsellers(self, request):
        queryset = self.get_queryset().order_by("-sold_count")[:10]
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def recommended(self, request):
        # Simple recommendation logic - can be enhanced
        queryset = self.get_queryset().order_by("?")[:5]
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@extend_schema(tags=["Category - API endpoint"])
class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all().prefetch_related(
        Prefetch("products", queryset=Product.objects.filter(is_active=True)),
        Prefetch("subcategory_set", queryset=SubCategory.objects.all()),
    )

    serializer_class = CategorySerializer
    lookup_field = "slug"

    @action(detail=True, methods=["get"])
    def products(self, request, slug=None):
        category = self.get_object()
        products = category.products.filter(is_active=True)

        page = self.paginate_queryset(products)
        if page is not None:
            serializer = ProductSerializer(
                page,
                many=True,
                context={"request": request},
            )
            return self.get_paginated_response(serializer.data)

        serializer = ProductSerializer(
            products,
            many=True,
            context={"request": request},
        )
        return Response(serializer.data)


@extend_schema(tags=["SubCategory - API endpoint"])
class SubCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SubCategory.objects.all()
    serializer_class = SubCategorySerializer
    lookup_field = "slug"

    @action(detail=True, methods=["get"])
    def products(self, request, slug=None):
        subcategory = self.get_object()
        products = Product.objects.filter(subcategory=subcategory, is_active=True)

        page = self.paginate_queryset(products)
        if page is not None:
            serializer = ProductSerializer(
                page,
                many=True,
                context={"request": request},
            )
            return self.get_paginated_response(serializer.data)

        serializer = ProductSerializer(
            products,
            many=True,
            context={"request": request},
        )
        return Response(serializer.data)


# @extend_schema(tags=["Wishlist - API endpoint"])
# class WishlistViewSet(viewsets.ModelViewSet):
#     serializer_class = WishlistSerializer
#     permission_classes = [IsAuthenticated]

#     def get_queryset(self):
#         return Wishlist.objects.filter(user=self.request.user).select_related("product")

#     def perform_create(self, serializer):
#         serializer.save(user=self.request.user)
