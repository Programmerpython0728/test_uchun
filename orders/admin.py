from django.contrib import admin
from .models import Order, Transaction

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'worker', 'price', 'status', 'created_at')
    list_filter = ('status', 'client', 'worker')
    search_fields = ('description',)
    readonly_fields = ('created_at',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'amount', 'is_paid', 'created_at')
    list_filter = ('is_paid',)
    readonly_fields = ('created_at',)