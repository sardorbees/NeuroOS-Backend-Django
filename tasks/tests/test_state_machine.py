import pytest
from tasks.models import Task, TaskState, User
from tasks.state_machine import TaskStateMachine, InvalidTaskTransition

@pytest.mark.django_db
def test_task_state_machine_valid_transitions():
    user = User.objects.create(username="testuser")
    task = Task.objects.create(title="Test Task", description="Test Desc", created_by=user)
    
    # Initial state should be AVAILABLE
    assert task.state == TaskState.AVAILABLE
    
    # AVAILABLE -> IN_PROGRESS
    TaskStateMachine.transition(task, TaskState.IN_PROGRESS)
    assert task.state == TaskState.IN_PROGRESS
    
    # IN_PROGRESS -> REVIEW
    TaskStateMachine.transition(task, TaskState.REVIEW)
    assert task.state == TaskState.REVIEW

    # REVIEW -> DONE
    TaskStateMachine.transition(task, TaskState.DONE)
    assert task.state == TaskState.DONE

@pytest.mark.django_db
def test_task_state_machine_invalid_transition():
    user = User.objects.create(username="testuser")
    task = Task.objects.create(title="Test Task", description="Test Desc", created_by=user)
    
    with pytest.raises(InvalidTaskTransition):
        TaskStateMachine.transition(task, TaskState.DONE)
