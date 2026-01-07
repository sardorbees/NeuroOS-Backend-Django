from .models import Task

class RBACService:
    @staticmethod
    def create_task(user, title, description, assigned_to=None):
        # SYSTEM может только создавать задачи
        if user.role not in ['SYSTEM', 'ADMIN', 'EXECUTOR']:
            raise PermissionError("Недостаточно прав для создания задачи")

        task = Task.objects.create(
            title=title,
            description=description,
            created_by=user,
            assigned_to=assigned_to
        )
        return task

    @staticmethod
    def update_task(user, task, **kwargs):
        # Только ADMIN и EXECUTOR могут редактировать задачи
        if user.role not in ['ADMIN', 'EXECUTOR']:
            raise PermissionError("Недостаточно прав для обновления задачи")

        for key, value in kwargs.items():
            setattr(task, key, value)
        task.save()
        return task

    @staticmethod
    def delete_task(user, task):
        # Только ADMIN может удалить задачу
        if user.role != 'ADMIN':
            raise PermissionError("Недостаточно прав для удаления задачи")
        task.delete()
