from django.urls import path
from .views import BudgetView, ExpenseView, BudgetSummaryView

urlpatterns = [
    path("create-budgets/", BudgetView.as_view(), name="budget-list-create"),
    path("get-budgets/", BudgetView.as_view(), name="budget-list-create"),
    path("update-budgets/", BudgetView.as_view(), name="budget-list-create"),
    path("delete-budgets/<int:pk>/", BudgetView.as_view(), name="budget-list-create"),
    path("create-expenses/", ExpenseView.as_view(), name="expense-create"),
    path("get-expenses/", ExpenseView.as_view(), name="expense-create"),
    path("update-expenses/", ExpenseView.as_view(), name="expense-create"),
    path("delete-expenses/<int:pk>/", ExpenseView.as_view(), name="expense-create"),
    path("get-budgets/summary/", BudgetSummaryView.as_view(), name="budget-summary"),
]
