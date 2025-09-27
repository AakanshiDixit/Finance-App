from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.timezone import now
import datetime

User = get_user_model()


class Budget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # optional for hackathon
    name = models.CharField(max_length=120, default='Monthly Budget')
    amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)  # total allowed in period
    start_date = models.DateField(blank=True, null=True)   # budget period start
    end_date = models.DateField(blank=True, null=True)     # budget period end

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.IntegerField(default=False)  # soft delete flag

    class Meta:
        db_table = 'budgets'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.amount}"


class Expense(models.Model):
    budget = models.ForeignKey(Budget, on_delete=models.CASCADE, related_name='expenses')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True, null=True)
    date = models.DateField(default=datetime.date.today)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.IntegerField(default=0)  # soft delete flag

    class Meta:
        db_table = 'expenses'
        ordering = ['-date']

    def __str__(self):
        return f"{self.category} - {self.amount}"
