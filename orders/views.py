from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Order, Transaction
from .serializers import OrderSerializer, OrderCreateSerializer, TransactionSerializer
from django.db import transaction as db_transaction


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-created_at')
    serializer_class = OrderSerializer

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return super().get_serializer_class()

    def get_permissions(self):
        if self.action in ['create', 'list', 'retrieve']:
            self.permission_classes = [permissions.IsAuthenticated]
        else:
            self.permission_classes = [permissions.IsAdminUser]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Order.objects.all()
        elif user.role == 'client':
            return Order.objects.filter(client=user)
        elif user.role == 'worker':
            # WebSocket qismida mutaxassisligi bo'yicha filtrlash qo'shiladi
            # Hozircha barcha buyurtmalarni ko'rsatamiz
            return Order.objects.all()
        return Order.objects.none()

    @action(detail=True, methods=['post'], url_path='pay')
    def pay_order(self, request, pk=None):
        order = self.get_object()
        if order.status != 'pending':
            return Response({'error': 'Order is not pending.'}, status=status.HTTP_400_BAD_REQUEST)

        with db_transaction.atomic():
            is_paid_successfully = True

            if is_paid_successfully:
                order.status = 'paid'
                order.save()

                Transaction.objects.create(
                    order=order,
                    amount=order.price,
                    is_paid=True,
                    payment_id="fake_payment_id_" + str(order.id)
                )


                return Response({'status': 'Payment successful', 'order_status': order.status},
                                status=status.HTTP_200_OK)
            else:
                order.status = 'canceled'
                order.save()
                return Response({'status': 'Payment failed', 'order_status': order.status},
                                status=status.HTTP_400_BAD_REQUEST)