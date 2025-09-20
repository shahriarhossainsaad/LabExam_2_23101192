from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class Employee(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=100)
    joining_date = models.DateField()

    def __str__(self):
        return self.name


class Task(models.Model):
    STATUS_PENDING = 'P'
    STATUS_IN_PROGRESS = 'I'
    STATUS_COMPLETED = 'C'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_COMPLETED, 'Completed'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_date = models.DateField()
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default=STATUS_PENDING)
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='tasks')

    def __str__(self):
        return self.title

    def clean(self):
        """Prevent assigning more than 5 pending tasks to the same employee."""
        super().clean()
        if not self.employee:
            return
        if self.status == self.STATUS_PENDING:
            qs = Task.objects.filter(employee=self.employee, status=self.STATUS_PENDING)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.count() >= 5:
                raise ValidationError("This employee already has 5 pending tasks.")

    def days_left(self):
        """Utility: days until due_date (can be negative if overdue)."""
        return (self.due_date - timezone.now().date()).days

    # Optional: enforce validation on direct .save() calls (comment out if you don't want this)
    def save(self, *args, **kwargs):
        self.full_clean()   # runs clean() and field validation
        super().save(*args, **kwargs)
