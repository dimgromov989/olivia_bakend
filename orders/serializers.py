from rest_framework import serializers

from cart.utils import get_or_create_cart
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    price_at_order = serializers.IntegerField(allow_null=True)
    total_price = serializers.IntegerField(read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product",
            "product_name",
            "price_at_order",
            "quantity",
            "total_price",
        ]
        read_only_fields = ['total_price', 'product_name']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "status",
            "status_display",
            "delivery_address",
            "phone",
            "comment",
            "total_price",
            "items",
            "created_at",
            "updated_at",
        ]


class OrderCreateSerializer(serializers.Serializer):
    delivery_address = serializers.CharField()
    phone = serializers.CharField(max_length=20)
    comment = serializers.CharField(required=False, allow_blank=True, default="")

    def validate(self, attrs):
        request = self.context["request"]
        cart = get_or_create_cart(request)
        if not cart.items.exists():
            raise serializers.ValidationError({"cart": "Корзина пуста"})
        return attrs

    def create(self, validated_data):
        request = self.context["request"]
        cart = get_or_create_cart(request)
        items = cart.items.select_related("product")

        order = Order.objects.create(
            user=request.user,
            delivery_address=validated_data["delivery_address"],
            phone=validated_data["phone"],
            comment=validated_data.get("comment", ""),
            total_price=cart.total_price,
        )

        OrderItem.objects.bulk_create(
            [
                OrderItem(
                    order=order,
                    product=item.product,
                    price_at_order=item.product.price,
                    quantity=item.quantity,
                )
                for item in items
            ]
        )

        cart.items.all().delete()
        return order