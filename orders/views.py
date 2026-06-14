from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Order
from .serializers import OrderCreateSerializer, OrderSerializer


@extend_schema_view(
    list=extend_schema(
        summary="Список заказов",
        description="Возвращает все заказы текущего пользователя.",
        tags=["Заказы"],
    ),
    retrieve=extend_schema(
        summary="Детали заказа",
        description="Возвращает один заказ текущего пользователя.",
        tags=["Заказы"],
    ),
    create=extend_schema(
        summary="Оформить заказ",
        description="Создаёт заказ из текущей корзины и очищает корзину.",
        request=OrderCreateSerializer,
        responses={
            201: OpenApiResponse(
                response=OrderSerializer, description="Заказ успешно создан"
            ),
            400: OpenApiResponse(description="Корзина пуста или ошибка валидации"),
        },
        tags=["Заказы"],
    ),
)
class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items")

    def get_serializer_class(self):
        if self.action == "create":
            return OrderCreateSerializer
        return OrderSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        output = OrderSerializer(order, context=self.get_serializer_context())
        return Response(output.data, status=status.HTTP_201_CREATED)
