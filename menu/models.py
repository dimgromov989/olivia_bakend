from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    class Meta:
        abstract = True


class Category(TimeStampedModel):
    name = models.CharField("Название категории", max_length=100)
    crm_id = models.CharField(
        "ID в r-keeper (RK7)",
        max_length=50,
        unique=True,
        null=True,
        blank=True,
        db_index=True,
        help_text="ID группы блюд в кассе. Не менять!",
    )
    image = models.ImageField(
        "Изображение категории", upload_to="menu/categories/", blank=True, null=True
    )
    sort_order = models.PositiveIntegerField("Порядок сортировки", default=0)
    is_active = models.BooleanField("Активна", default=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Категория меню"
        verbose_name_plural = "Категории меню"

    def __str__(self):
        return self.name


class Product(TimeStampedModel):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="Категория",
    )
    name = models.CharField("Название товара", max_length=200)
    description = models.TextField("Описание / Состав", blank=True)
    image = models.ImageField(
        "Изображение товара", upload_to="menu/products/", blank=True, null=True
    )
    price = models.PositiveIntegerField(
        "Цена (₽)",
        help_text="Цена в целых рублях, без копеек",
    )
    old_price = models.PositiveIntegerField(
        "Старая цена (₽)",
        null=True,
        blank=True,
        help_text="Если пусто, скидки нет. Не указывайте 0.",
    )
    crm_id = models.CharField(
        "ID в r-keeper (RK7)",
        max_length=50,
        unique=True,
        null=True,
        blank=True,
        db_index=True,
        help_text="ID блюда в кассе. Не менять!",
    )
    quantity = models.PositiveIntegerField("Количество", default=0)
    weight = models.PositiveIntegerField(
        "Вес (г)",
        blank=True,
        null=True,
        validators=[
            MinValueValidator(1, message="Вес не может быть меньше 1 г"),
            MaxValueValidator(100_000, message="Вес слишком большой"),
        ],
        help_text="Вес в граммах, например 500",
    )
    is_available = models.BooleanField(
        "В наличии?",
        default=True,
        help_text="Отмечайте, если товар можно купить.",
    )
    is_active = models.BooleanField("Отображать в меню", default=True)
    is_out_of_stock = models.BooleanField("Стоп-лист", default=False)

    class Meta:
        ordering = ["name"]
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        constraints = [
            models.UniqueConstraint(
                fields=["category", "name"], name="unique_product_name_in_category"
            )
        ]

    def __str__(self):
        return self.name
