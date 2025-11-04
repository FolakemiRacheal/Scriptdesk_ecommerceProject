from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, ProductViewSet, SubCategoryViewSet


app_name = "products"

router = DefaultRouter()

router.register(prefix="products", viewset=ProductViewSet, basename="product")
router.register(prefix="categories", viewset=CategoryViewSet, basename="category")
router.register(prefix="subcategories", viewset=SubCategoryViewSet, basename="subcategory")


urlpatterns = [
    path(
        route=f"{app_name}/",
        view=include((router.urls, app_name), namespace=app_name),
    ),
]
