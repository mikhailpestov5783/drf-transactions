from decimal import Decimal, InvalidOperation
from uuid import UUID

from django.db import transaction as db_transaction
from django.db.utils import IntegrityError
from django.db.models import F
from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Wallet, Transaction
from .serializers import WalletSerializer
from .tasks import process_successful_transaction


class WalletViewSet(viewsets.ModelViewSet):
    queryset = Wallet.objects.all()
    serializer_class = WalletSerializer

@api_view(['POST'])
def transfer(request):
    from_account = request.data.get('from')
    to_account = request.data.get('to')
    amount = request.data.get('amount')
    request_id = request.data.get('request_id')

    if not all([from_account, to_account, amount, request_id]):
        return Response({'error': 'Missing required fields'}, status=400)

    try:
        amount = Decimal(amount)
        if amount <= 0:
            return Response({'error': 'Amount must be positive'}, status=400)
    except (InvalidOperation, TypeError):
        return Response({'error': 'Invalid amount'}, status=400)
    try:
        request_id = UUID(request_id)
    except Exception:
        return Response({'error': 'Invalid request_id (must be UUID4 string)'}, status=400)

    with db_transaction.atomic():
        wallets = (
            Wallet.objects.select_for_update()
            .filter(account__in=[from_account, to_account, 'admin'])
        )
        wallet_map = {w.account: w for w in wallets}
        from_wallet = wallet_map.get(from_account)
        to_wallet = wallet_map.get(to_account)
        admin_wallet = wallet_map.get('admin')
        if not from_wallet or not to_wallet or not admin_wallet:
            return Response({'error': 'One or both wallets or admin not found'}, status=400)
        if from_wallet.id == to_wallet.id:
            return Response({'error': 'Cannot transfer to the same wallet'}, status=400)

        fee = Decimal('0')
        if amount > Decimal('1000'):
            fee = (amount * Decimal('0.1')).quantize(Decimal('0.01'))
        total = amount + fee
        if from_wallet.balance < total:
            return Response({'error': 'Insufficient funds'}, status=400)

        # Списываем сумму с учетом комиссии
        from_wallet.balance = F("balance") - total
        to_wallet.balance = F("balance") + amount
        if fee > 0:
            admin_wallet.balance = F("balance") + fee
            admin_wallet.save()
        from_wallet.save()
        to_wallet.save()

        try:
            transaction_obj = Transaction.objects.create(
                amount=amount,
                from_wallet=from_wallet,
                to_wallet=to_wallet,
                request_id=request_id,
            )
        except IntegrityError:
            return Response({'error': 'Transaction already exists'}, status=400)

        db_transaction.on_commit(process_successful_transaction.delay)

        response_data = {
            'transaction_id': transaction_obj.id,
            'request_id': str(transaction_obj.request_id),
            'amount': str(transaction_obj.amount),
            'from': from_wallet.account,
            'to': to_wallet.account,
            'created_at': transaction_obj.created_at,
        }
        if fee > 0:
            response_data['fee'] = str(fee)
        return Response(response_data, status=201)
