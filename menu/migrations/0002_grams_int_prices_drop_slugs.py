from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import migrations, models


def convert_product_units_and_cms(apps, schema_editor):
    Product = apps.get_model("menu", "Product")
    PageBlock = apps.get_model("cms", "PageBlock")

    slug_to_id = {product.slug: product.id for product in Product.objects.all() if product.slug}

    for block in PageBlock.objects.all():
        payload = dict(block.payload or {})
        slugs = payload.pop("product_slugs", None)
        if slugs:
            payload["product_ids"] = [slug_to_id[slug] for slug in slugs if slug in slug_to_id]
            block.payload = payload
            block.save(update_fields=["payload"])

    for product in Product.objects.all():
        if product.weight is not None:
            product.weight = int(round(float(product.weight) * 1000))
        product.price = int(product.price or 0)
        if product.old_price is None or product.old_price == 0:
            product.old_price = None
        else:
            product.old_price = int(product.old_price)
        product.save()


class Migration(migrations.Migration):
    dependencies = [
        ("menu", "0001_initial"),
        ("cms", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(convert_product_units_and_cms, migrations.RunPython.noop),
        migrations.RemoveField(model_name="category", name="slug"),
        migrations.RemoveField(model_name="product", name="slug"),
        migrations.AlterField(
            model_name="product",
            name="price",
            field=models.PositiveIntegerField(
                help_text="Цена в целых рублях, без копеек",
                verbose_name="Цена (₽)",
            ),
        ),
        migrations.AlterField(
            model_name="product",
            name="old_price",
            field=models.PositiveIntegerField(
                blank=True,
                help_text="Если пусто, скидки нет. Не указывайте 0.",
                null=True,
                verbose_name="Старая цена (₽)",
            ),
        ),
        migrations.AlterField(
            model_name="product",
            name="weight",
            field=models.PositiveIntegerField(
                blank=True,
                help_text="Вес в граммах, например 500",
                null=True,
                validators=[
                    MinValueValidator(1, message="Вес не может быть меньше 1 г"),
                    MaxValueValidator(100000, message="Вес слишком большой"),
                ],
                verbose_name="Вес (г)",
            ),
        ),
        migrations.AlterField(
            model_name="product",
            name="quantity",
            field=models.PositiveIntegerField(default=0, verbose_name="Количество"),
        ),
    ]
