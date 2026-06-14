from django.conf import settings
from django.db import models
from django.db.models import Sum, F

from menu.models import Product


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новый"
        CONFIRMED = "confirmed", "Подтверждён"
        PREPARING = "preparing", "Готовится"
        DELIVERING = "delivering", "Доставляется"
        COMPLETED = "completed", "Завершён"
        CANCELLED = "cancelled", "Отменён"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
        verbose_name="Пользователь",
    )
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )
    delivery_address = models.TextField("Адрес доставки")
    phone = models.CharField("Телефон", max_length=20)
    comment = models.TextField("Комментарий", blank=True)
    total_price = models.DecimalField(
        "Сумма заказа", max_digits=10, decimal_places=2, default=0
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField("Обновлён", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def __str__(self):
        user_info = self.user.email if self.user else "Гость"
        return f"Заказ #{self.pk} — {user_info}"

    def recalculate_total(self):
        """Пересчитать общую сумму заказа из всех позиций."""
        result = self.items.aggregate(
            total=Sum(F('price_at_order') * F('quantity'))
        )
        self.total_price = result['total'] or 0
        self.save(update_fields=['total_price', 'updated_at'])


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Заказ",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        verbose_name="Товар",
    )

    price_at_order = models.DecimalField(
        "Цена на момент заказа", 
        max_digits=8, 
        decimal_places=2,
        null=True,
        blank=True,
    )
    quantity = models.PositiveIntegerField("Количество", default=1)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def total_price(self):
        """Сумма по этой позиции."""
        if self.price_at_order is None:
            return 0
        return self.price_at_order * self.quantity

    def save(self, *args, **kwargs):
        """Автозаполнение цены при сохранении."""
        if not self.price_at_order and self.product:
            self.price_at_order = self.product.price
        super().save(*args, **kwargs)
        if self.order_id:
            self.order.recalculate_total()

    def delete(self, *args, **kwargs):
        """При удалении позиции тоже пересчитываем сумму заказа."""
        order = self.order
        super().delete(*args, **kwargs)
        if order.pk:
            order.recalculate_total()