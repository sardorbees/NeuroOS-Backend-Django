from django.db import transaction
from .models import Task, TaskState
from .state_machine import TaskStateMachine, InvalidTaskTransition
from wallet.models import Ledger, Wallet

class TaskServiceError(Exception):
    code = "TASK_ERROR"

class TaskTakenError(TaskServiceError):
    code = "TASK_TAKEN"

@transaction.atomic
def take_task(task_id: str, user):
    """
    EXECUTOR takes a task: available -> in_progress
    Section 11.2: create task_hold once.
    """
    task = Task.objects.select_for_update().get(id=task_id)
    
    # RBAC check
    if user.role != 'EXECUTOR':
        raise PermissionError("Only EXECUTORS can take tasks")

    # State check
    if task.state != TaskState.AVAILABLE:
        raise InvalidTaskTransition(f"Task is in state {task.state}")

    # Ledger: task_hold (+price)
    # This will fail with IntegrityError if task_hold already exists for this task_id
    Ledger.objects.create(
        user=user,
        type=Ledger.TYPE_TASK_HOLD,
        amount=task.price,
        reference_task_id=task.id
    )

    task.assigned_to = user
    TaskStateMachine.transition(task, TaskState.IN_PROGRESS)
    return task

@transaction.atomic
def submit_task(task_id: str, user):
    """
    EXECUTOR submits a task: in_progress -> review
    """
    task = Task.objects.select_for_update().get(id=task_id)

    if user != task.assigned_to:
        raise PermissionError("You are not the assignee of this task")

    TaskStateMachine.transition(task, TaskState.REVIEW)
    return task

@transaction.atomic
def system_create_task(title, description, price, created_by, deadline_at=None):
    from decimal import Decimal
    price = Decimal(str(price))
    if created_by.role != 'SYSTEM':
        raise PermissionError("Only SYSTEM role can create system tasks")
    
    return Task.objects.create(
        title=title,
        description=description,
        price=price,
        created_by=created_by,
        deadline_at=deadline_at,
        state=TaskState.AVAILABLE
    )

@transaction.atomic
def admin_review_task(task_id: str, admin, action: str):
    """
    ADMIN reviews a task: review -> done or review -> rejected
    """
    if admin.role != 'ADMIN':
        raise PermissionError("Only ADMIN can review tasks")

    task = Task.objects.select_for_update().get(id=task_id)
    
    if action == 'approve':
        # review -> done
        TaskStateMachine.transition(task, TaskState.DONE)
        # Note: payout logic usually happens after 'done', 
        # but spec doesn't explicitly link task_done to wallet balance here.
        # Section 8 says task_hold is +price. 
        # Usually, task_release is -price if cancelled.
    elif action == 'reject':
        # review -> rejected
        TaskStateMachine.transition(task, TaskState.REJECTED)
    else:
        raise ValueError("Invalid review action")
    
    return task

