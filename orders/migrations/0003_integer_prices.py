from django.db import migrations, models


def convert_order_prices(apps, schema_editor):
    Order = apps.get_model("orders", "Order")
    OrderItem = apps.get_model("orders", "OrderItem")

    for item in OrderItem.objects.all():
        if item.price_at_order is not None:
            item.price_at_order = int(item.price_at_order)
            item.save(update_fields=["price_at_order"])

    for order in Order.objects.all():
        order.total_price = int(order.total_price or 0)
        order.save(update_fields=["total_price"])


class Migration(migrations.Migration):
    dependencies = [
        ("orders", "0002_remove_orderitem_product_name_and_more"),
        ("menu", "0002_grams_int_prices_drop_slugs"),
    ]

    operations = [
        migrations.RunPython(convert_order_prices, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="order",
            name="total_price",
            field=models.PositiveIntegerField(default=0, verbose_name="Сумма заказа (₽)"),
        ),
        migrations.AlterField(
            model_name="orderitem",
            name="price_at_order",
            field=models.PositiveIntegerField(
                blank=True,
                null=True,
                verbose_name="Цена на момент заказа (₽)",
            ),
        ),
    ]
