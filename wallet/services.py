from django.db import transaction
from django.utils import timezone
from .models import Wallet, Withdrawal, Ledger
from django.contrib.auth import get_user_model

User = get_user_model()

class WalletServiceError(Exception):
    pass

class InsufficientFunds(WalletServiceError):
    pass

class WithdrawalExists(WalletServiceError):
    pass

class InvalidWithdrawalState(WalletServiceError):
    pass

@transaction.atomic
def withdraw_request(user: User, amount):
    """
    Section 9.1: EXECUTOR requests withdrawal.
    """
    from decimal import Decimal
    amount = Decimal(str(amount))
    # SELECT users FOR UPDATE
    wallet, _ = Wallet.objects.select_for_update().get_or_create(user=user)

    # Preconditions
    active_exists = Withdrawal.objects.filter(
        wallet=wallet, 
        status__in=[Withdrawal.STATUS_REQUESTED, Withdrawal.STATUS_APPROVED]
    ).exists()
    if active_exists:
        raise WithdrawalExists("Active withdrawal exists")

    if wallet.balance_available < amount:
        raise InsufficientFunds("Insufficient available balance")

    # Effects
    withdrawal = Withdrawal.objects.create(
        wallet=wallet,
        amount=amount,
        status=Withdrawal.STATUS_REQUESTED
    )

    wallet.balance_available -= amount
    wallet.balance_pending += amount
    wallet.save(update_fields=['balance_available', 'balance_pending'])

    # Ledger: withdraw_hold amount = -amount
    Ledger.objects.create(
        user=user,
        type=Ledger.TYPE_WITHDRAW_HOLD,
        amount=-amount,
        reference_withdrawal_id=withdrawal.id
    )

    return withdrawal

@transaction.atomic
def approve_withdrawal(withdrawal_id, admin: User):
    """
    Section 9.2: ADMIN approves requested withdrawal.
    """
    withdrawal = Withdrawal.objects.select_for_update().get(id=withdrawal_id)
    
    if withdrawal.status != Withdrawal.STATUS_REQUESTED:
        raise InvalidWithdrawalState(f"Cannot approve from {withdrawal.status}")

    withdrawal.status = Withdrawal.STATUS_APPROVED
    withdrawal.reviewed_by = admin
    withdrawal.reviewed_at = timezone.now()
    withdrawal.save(update_fields=['status', 'reviewed_by', 'reviewed_at'])
    
    return withdrawal

@transaction.atomic
def reject_withdrawal(withdrawal_id, admin: User):
    """
    Section 9.3: ADMIN rejects requested or approved withdrawal.
    """
    withdrawal = Withdrawal.objects.select_for_update().get(id=withdrawal_id)
    wallet = Wallet.objects.select_for_update().get(id=withdrawal.wallet_id)

    if withdrawal.status not in [Withdrawal.STATUS_REQUESTED, Withdrawal.STATUS_APPROVED]:
        raise InvalidWithdrawalState(f"Cannot reject from {withdrawal.status}")

    withdrawal.status = Withdrawal.STATUS_REJECTED
    withdrawal.reviewed_by = admin
    withdrawal.reviewed_at = timezone.now()
    withdrawal.rejected_at = timezone.now()
    withdrawal.save(update_fields=['status', 'reviewed_by', 'reviewed_at', 'rejected_at'])

    # Balance effects
    wallet.balance_available += withdrawal.amount
    wallet.balance_pending -= withdrawal.amount
    wallet.save(update_fields=['balance_available', 'balance_pending'])

    # Ledger: withdraw_release amount = +amount
    Ledger.objects.create(
        user=wallet.user,
        type=Ledger.TYPE_WITHDRAW_RELEASE,
        amount=withdrawal.amount,
        reference_withdrawal_id=withdrawal.id
    )
    
    return withdrawal

@transaction.atomic
def pay_withdrawal(withdrawal_id, admin: User):
    """
    Section 9.4: ADMIN marks approved withdrawal as paid.
    """
    withdrawal = Withdrawal.objects.select_for_update().get(id=withdrawal_id)
    wallet = Wallet.objects.select_for_update().get(id=withdrawal.wallet_id)

    if withdrawal.status != Withdrawal.STATUS_APPROVED:
        raise InvalidWithdrawalState(f"Cannot pay from {withdrawal.status}")

    withdrawal.status = Withdrawal.STATUS_PAID
    withdrawal.paid_at = timezone.now()
    withdrawal.reviewed_by = admin
    withdrawal.save(update_fields=['status', 'paid_at', 'reviewed_by'])

    # Balance effects
    wallet.balance_pending -= withdrawal.amount
    wallet.save(update_fields=['balance_pending'])

    # Ledger: withdraw_paid amount = 0 (audit-only)
    Ledger.objects.create(
        user=wallet.user,
        type=Ledger.TYPE_WITHDRAW_PAID,
        amount=0,
        reference_withdrawal_id=withdrawal.id
    )
    
    return withdrawal

