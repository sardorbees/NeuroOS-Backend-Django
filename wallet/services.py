from django.db import transaction
from django.utils import timezone
from .models import Wallet, Withdrawal, Ledger
from django.contrib.auth import get_user_model

User = get_user_model()

# Errors
class WalletError(Exception): pass
class WithdrawalExists(WalletError): pass
class InsufficientFunds(WalletError): pass
class InvalidWithdrawalState(WalletError): pass


@transaction.atomic
def withdraw_request(user: User, amount):
    wallet, _ = Wallet.objects.select_for_update().get_or_create(user=user)

    # Проверка активных выводов
    if wallet.withdrawals.filter(status__in=[Withdrawal.STATUS_REQUESTED, Withdrawal.STATUS_APPROVED]).exists():
        raise WithdrawalExists("Active withdrawal exists")

    if wallet.balance_available < amount:
        raise InsufficientFunds("Not enough balance")

    withdrawal = Withdrawal.objects.create(wallet=wallet, amount=amount, status=Withdrawal.STATUS_REQUESTED)

    wallet.balance_available -= amount
    wallet.balance_pending += amount
    wallet.save(update_fields=["balance_available", "balance_pending"])

    Ledger.objects.create(wallet=wallet, withdrawal=withdrawal, type=Ledger.TYPE_WITHDRAW_HOLD, amount=-amount)

    return withdrawal


@transaction.atomic
def approve_withdrawal(withdrawal: Withdrawal, admin: User):
    if withdrawal.status != Withdrawal.STATUS_REQUESTED:
        raise InvalidWithdrawalState(f"Cannot approve withdrawal {withdrawal.id}: status is {withdrawal.status}")
    withdrawal.status = Withdrawal.STATUS_APPROVED
    withdrawal.reviewed_by = admin
    withdrawal.reviewed_at = timezone.now()
    withdrawal.save(update_fields=["status", "reviewed_by", "reviewed_at"])


@transaction.atomic
def reject_withdrawal(withdrawal: Withdrawal, admin: User):
    if withdrawal.status == Withdrawal.STATUS_REJECTED:
        return  # уже отклонено
    if withdrawal.status == Withdrawal.STATUS_PAID:
        raise InvalidWithdrawalState(f"Cannot reject withdrawal {withdrawal.id}: status is {withdrawal.status}")

    wallet = Wallet.objects.select_for_update().get(id=withdrawal.wallet_id)

    withdrawal.status = Withdrawal.STATUS_REJECTED
    withdrawal.reviewed_by = admin
    withdrawal.reviewed_at = timezone.now()
    withdrawal.save(update_fields=["status", "reviewed_by", "reviewed_at"])

    wallet.balance_available += withdrawal.amount
    wallet.balance_pending -= withdrawal.amount
    wallet.save(update_fields=["balance_available", "balance_pending"])

    Ledger.objects.create(wallet=wallet, withdrawal=withdrawal, type=Ledger.TYPE_WITHDRAW_RELEASE, amount=withdrawal.amount)


@transaction.atomic
def pay_withdrawal(withdrawal: Withdrawal, admin: User):
    if withdrawal.status != Withdrawal.STATUS_APPROVED:
        raise InvalidWithdrawalState(f"Cannot pay withdrawal {withdrawal.id}: status is {withdrawal.status}")

    wallet = Wallet.objects.select_for_update().get(id=withdrawal.wallet_id)

    withdrawal.status = Withdrawal.STATUS_PAID
    withdrawal.paid_at = timezone.now()
    withdrawal.reviewed_by = admin
    withdrawal.reviewed_at = timezone.now()
    withdrawal.save(update_fields=["status", "paid_at", "reviewed_by", "reviewed_at"])

    wallet.balance_pending -= withdrawal.amount
    wallet.save(update_fields=["balance_pending"])

    Ledger.objects.create(wallet=wallet, withdrawal=withdrawal, type=Ledger.TYPE_WITHDRAW_PAID, amount=0)

# wallet/services.py
from django.db import transaction
from api_errors.exceptions import InsufficientFundsError
from .models import Wallet


@transaction.atomic
def withdraw(*, user, amount):
    wallet = Wallet.objects.select_for_update().get(user=user)

    if wallet.balance_available < amount:
        raise InsufficientFundsError(
            "Insufficient available balance"
        )

    wallet.balance_available -= amount
    wallet.balance_pending += amount

    wallet.save(update_fields=["balance_available", "balance_pending"])

