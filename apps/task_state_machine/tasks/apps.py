from django.apps import AppConfig


class TaskStateMachineConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.task_state_machine"
    label = "task_state_machine"