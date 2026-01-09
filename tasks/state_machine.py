from .models import TaskState


class InvalidTaskTransition(Exception):
    pass


class TaskStateMachine:
    """
    Task state transition rules
    """

    transitions = {
        TaskState.AVAILABLE: {TaskState.IN_PROGRESS, TaskState.CANCELLED},
        TaskState.IN_PROGRESS: {TaskState.REVIEW, TaskState.CANCELLED},
        TaskState.REVIEW: {TaskState.DONE, TaskState.REJECTED, TaskState.CANCELLED},
        TaskState.DONE: set(),
        TaskState.REJECTED: set(),
        TaskState.CANCELLED: set(),
    }

    @classmethod
    def can_transition(cls, from_state: str, to_state: str) -> bool:
        return to_state in cls.transitions.get(from_state, set())

    @classmethod
    def transition(cls, task, to_state: str):
        if not cls.can_transition(task.state, to_state):
            raise InvalidTaskTransition(
                f"Invalid transition: {task.state} → {to_state}"
            )

        task.state = to_state
        task.save()
        return task
