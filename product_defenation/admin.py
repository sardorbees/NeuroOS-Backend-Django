from django.contrib import admin
from django.utils.html import format_html
from django.urls import path
from django.shortcuts import redirect
from django.utils import timezone
from django.urls import reverse

from .models import Ledger, Withdraw, TaskHold


@admin.register(Ledger)
class LedgerEntryAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'type', 'amount', 'balance_before', 'balance_after', 'created_at')
    list_filter = ('type', 'created_at')
    search_fields = ('user__username', 'meta')


@admin.register(TaskHold)
class TaskHoldAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'task_id', 'amount', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username',)


@admin.register(Withdraw)
class WithdrawAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'amount', 'status', 'ledger_entry', 'created_at', 'updated_at', 'action_buttons')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'request_hash')

    def action_buttons(self, obj):
        approve_url = reverse('admin:withdraw-approve', args=[obj.id])
        pay_url = reverse('admin:withdraw-pay', args=[obj.id])
        reject_url = reverse('admin:withdraw-reject', args=[obj.id])
        return format_html(
            '<a class="button" href="{}">Approve</a>&nbsp;'
            '<a class="button" href="{}">Pay</a>&nbsp;'
            '<a class="button" href="{}">Reject</a>',
            approve_url,
            pay_url,
            reject_url
        )
    action_buttons.short_description = 'Actions'
    action_buttons.allow_tags = True

    # get_urls с кастомными путями
    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('<int:withdraw_id>/approve/', self.admin_site.admin_view(self.approve_withdraw), name='withdraw-approve'),
            path('<int:withdraw_id>/pay/', self.admin_site.admin_view(self.pay_withdraw), name='withdraw-pay'),
            path('<int:withdraw_id>/reject/', self.admin_site.admin_view(self.reject_withdraw), name='withdraw-reject'),
        ]
        return custom_urls + urls

    # обработчики
    def approve_withdraw(self, request, withdraw_id, *args, **kwargs):
        withdraw = Withdraw.objects.get(pk=withdraw_id)
        if withdraw.status != 'pending':
            self.message_user(request, "Cannot approve", level='error')
        else:
            withdraw.status = 'approved'
            withdraw.save()
            self.message_user(request, "Withdraw approved")
        from django.shortcuts import redirect
        return redirect(request.META.get('HTTP_REFERER'))

    def pay_withdraw(self, request, withdraw_id, *args, **kwargs):
        withdraw = Withdraw.objects.get(pk=withdraw_id)
        if withdraw.status != 'approved':
            self.message_user(request, "Cannot pay before approval", level='error')
        else:
            withdraw.status = 'paid'
            withdraw.save()
            self.message_user(request, "Withdraw paid")
        from django.shortcuts import redirect
        return redirect(request.META.get('HTTP_REFERER'))

    def reject_withdraw(self, request, withdraw_id, *args, **kwargs):
        withdraw = Withdraw.objects.get(pk=withdraw_id)
        if withdraw.status not in ['pending', 'approved']:
            self.message_user(request, "Cannot reject in current state", level='error')
        else:
            withdraw.status = 'rejected'
            withdraw.save()
            self.message_user(request, "Withdraw rejected")
        from django.shortcuts import redirect
        return redirect(request.META.get('HTTP_REFERER'))
