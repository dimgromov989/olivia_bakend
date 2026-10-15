from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    min_num = 0
    fields = ['product', 'quantity', 'price_at_order', 'total_price']
    readonly_fields = ['total_price']
    autocomplete_fields = ['product']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'total_price', 'phone', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['phone', 'delivery_address', 'user__email']
    list_editable = ['status']
    date_hierarchy = 'created_at'
    inlines = [OrderItemInline]
    readonly_fields = ['total_price', 'created_at', 'updated_at']

    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'status', 'phone', 'delivery_address', 'comment')
        }),
        ('Финансы', {
            'fields': ('total_price',)
        }),
        ('Мета-данные', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'quantity', 'price_at_order', 'total_price']
    list_filter = ['product__category']