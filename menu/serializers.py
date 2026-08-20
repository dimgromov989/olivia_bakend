from rest_framework import serializers

from .models import Category, Product


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    image = serializers.SerializerMethodField()
    price = serializers.IntegerField()
    old_price = serializers.IntegerField(allow_null=True)
    weight = serializers.IntegerField(allow_null=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "category_name",
            "image",
            "description",
            "weight",
            "quantity",
            "is_available",
            "is_out_of_stock",
            "price",
            "old_price",
        ]

    def get_image(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class MenuSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "products"]
