from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Employee, Task

# Inline formset to validate pending-task limit when editing/adding tasks inside Employee admin
class TaskInlineFormset(forms.BaseInlineFormSet):
    def clean(self):
        super().clean()
        pending_count = 0
        for form in self.forms:
            # skip empty forms
            if not hasattr(form, "cleaned_data") or not form.cleaned_data:
                continue
            # skip deleted items
            if self.can_delete and form.cleaned_data.get('DELETE', False):
                continue
            status = form.cleaned_data.get('status')
            if status == Task.STATUS_PENDING:
                pending_count += 1

        if pending_count > 5:
            raise ValidationError("An employee cannot have more than 5 pending tasks (after this change).")

class TaskInline(admin.TabularInline):
    model = Task
    formset = TaskInlineFormset
    extra = 1
    fields = ('title', 'status', 'due_date', 'description')
    show_change_link = True

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'department', 'joining_date')
    search_fields = ('name', 'email')
    list_filter = ('department',)
    inlines = [TaskInline]

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'get_employee_name', 'status', 'due_date', 'days_left_display')
    search_fields = ('title',)
    list_filter = ('status', 'due_date', 'employee__department')

    def get_employee_name(self, obj):
        return obj.employee.name
    get_employee_name.short_description = 'Employee'

    def days_left_display(self, obj):
        return obj.days_left()
    days_left_display.short_description = 'Days Left'
