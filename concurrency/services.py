from django.db import transaction
from django.db.models import F
from django.core.exceptions import ValidationError
from rest_framework.exceptions import APIException
from .models import User, Ledger, Task

class InvalidStateTransition(APIException):
    status_code = 409
    default_detail = 'Task hold already exists'
    default_code = 'invalid_state_transition'

class FinanceService:

    @staticmethod
    @transaction.atomic
    def hold_task(user_id: int, task_id: int, amount: float):
        # SELECT FOR UPDATE пользователя
        user = User.objects.select_for_update().get(pk=user_id)
        task = Task.objects.get(pk=task_id)

        # Проверка инварианта task_hold
        if Ledger.objects.filter(reference_task=task, type=Ledger.TASK_HOLD).exists():
            raise InvalidStateTransition("Task hold already exists")

        if user.balance_available < amount:
            raise ValidationError("Insufficient balance")

        # Обновляем баланс в транзакции
        user.balance_available = F('balance_available') - amount
        user.balance_frozen = F('balance_frozen') + amount
        user.save(update_fields=['balance_available', 'balance_frozen'])

        # Создаём запись в ledger и возвращаем объект
        ledger = Ledger.objects.create(
            user=user,
            reference_task=task,
            type=Ledger.TASK_HOLD,
            amount=amount
        )

        return ledger

