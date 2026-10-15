from django.db.models import Prefetch
from drf_spectacular.utils import extend_schema
from rest_framework import generics

from .models import Category, Product
from .serializers import CategorySerializer, MenuSerializer


@extend_schema(
    summary="Получить список категорий",
    description="Возвращает все активные категории",
    tags=["Меню"],
)
class CategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(is_active=True).order_by("sort_order")


@extend_schema(
    summary="Получить всё меню",
    description="Возвращает все активные категории с активными товарами.",
    tags=["Меню"],
)
class MenuListView(generics.ListAPIView):
    serializer_class = MenuSerializer

    def get_queryset(self):
        active_products = Prefetch(
            "products",
            queryset=Product.objects.filter(is_active=True)
            .select_related("category")
            .order_by("name"),
        )
        return (
            Category.objects.filter(is_active=True)
            .prefetch_related(active_products)
            .order_by("sort_order")
        )
