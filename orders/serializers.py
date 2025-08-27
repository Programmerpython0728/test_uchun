from rest_framework import serializers
from .models import Order, Transaction

class OrderSerializer(serializers.ModelSerializer):
    client = serializers.ReadOnlyField(source='client.username')

    class Meta:
        model = Order
        fields = ['id', 'client', 'description', 'price', 'status', 'created_at']
        read_only_fields = ['status', 'client', 'price']

class OrderCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['description', 'price']

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['id', 'order', 'amount', 'payment_id', 'is_paid', 'created_at']
        read_only_fields = ['is_paid', 'created_at']