from decimal import Decimal
from django.db import transaction
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

from .models import Balance, Ledger

User = get_user_model()


class MoneyService:
    """
    Единственный разрешённый вход для изменения денег
    """

    @staticmethod
    @transaction.atomic
    def apply(
        *,
        user_id: int,
        amount: Decimal,
        operation: str,
        reference: str = "",
        meta: dict | None = None,
    ) -> Ledger:

        if amount == 0:
            raise ValidationError("Amount cannot be zero")

        # 1️⃣ SELECT user FOR UPDATE
        user = User.objects.select_for_update().get(id=user_id)

        balance, _ = Balance.objects.select_for_update().get_or_create(
            user=user,
            defaults={"amount": Decimal("0")},
        )

        balance_before = balance.amount
        balance_after = balance_before + amount

        if balance_after < 0:
            raise ValidationError("Insufficient funds")

        # 2️⃣ INSERT ledger (SOURCE OF TRUTH)
        ledger = Ledger.objects.create(
            user=user,
            amount=amount,
            operation=operation,
            balance_before=balance_before,
            balance_after=balance_after,
            reference=reference,
            meta=meta or {},
        )

        # 3️⃣ UPDATE balance_* (кэш)
        balance.amount = balance_after
        balance.save(update_fields=["amount", "updated_at"])

        # 4️⃣ COMMIT (автоматически)
        return ledger
