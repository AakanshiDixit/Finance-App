from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Budget, Expense
from .serializers import BudgetSerializer, ExpenseSerializer
from budgetproj.utils import predict_budget

class BudgetView(APIView):
    def post(self, request):
        try:
            action = request.data.get('action')

            if action == 'create-budget':
                serializer = BudgetSerializer(data=request.data)
                if serializer.is_valid():
                    serializer.save()
                    return Response({
                        'success': True,
                        'message': "Budget created successfully",
                        'data': serializer.data
                    }, status=status.HTTP_201_CREATED)

                return Response({
                    'success': False,
                    'message': "Budget creation failed",
                    'data': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)

            elif action == 'get-budgets':
                pk = request.data.get('pk')
                if pk:
                    budget = get_object_or_404(Budget, pk=pk)
                    serializer = BudgetSerializer(budget)
                    return Response({
                        'success': True,
                        'message': "Budget fetched successfully",
                        'data': serializer.data
                    }, status=status.HTTP_200_OK)
                else:
                    budgets = Budget.objects.all()
                    serializer = BudgetSerializer(budgets, many=True)
                    return Response({
                        'success': True,
                        'message': "All budgets fetched successfully",
                        'data': serializer.data
                    }, status=status.HTTP_200_OK)

            return Response({
                'success': False,
                'message': "Invalid action"
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request):
        try:
            pk = request.data.get('pk')
            if pk is None:
                return Response({
                    'success': False,
                    'message': 'Budget ID is required.'
                }, status=status.HTTP_400_BAD_REQUEST)

            budget = get_object_or_404(Budget, pk=pk)
            serializer = BudgetSerializer(budget, data=request.data, partial=True)

            if serializer.is_valid():
                serializer.save()
                return Response({
                    'success': True,
                    'message': "Budget updated successfully",
                    'data': serializer.data
                }, status=status.HTTP_200_OK)

            return Response({
                'success': False,
                'message': "Validation failed",
                'data': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk=None):
        try:
            if pk is None:
                return Response({
                    'success': False,
                    'message': 'Budget ID is required.'
                }, status=status.HTTP_400_BAD_REQUEST)

            budget = get_object_or_404(Budget, pk=pk)
            budget.delete()  # Hard delete, or use soft delete if you add is_deleted field
            return Response({
                'success': True,
                'message': 'Budget deleted successfully.'
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)




class ExpenseView(APIView):
    def post(self, request):
        try:
            action = request.data.get('action')

            if action == 'create-expense':
                serializer = ExpenseSerializer(data=request.data)
                if serializer.is_valid():
                    serializer.save()
                    return Response({
                        'success': True,
                        'message': "Expense created successfully",
                        'data': serializer.data
                    }, status=status.HTTP_201_CREATED)

                return Response({
                    'success': False,
                    'message': "Expense creation failed",
                    'data': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)

            elif action == 'get-expenses':
                pk = request.data.get('id')
                if pk:
                    expense = get_object_or_404(Expense, pk=pk, is_deleted=0)
                    serializer = ExpenseSerializer(expense)
                    return Response({
                        'success': True,
                        'message': "Expense fetched successfully",
                        'data': serializer.data
                    }, status=status.HTTP_200_OK)
                else:
                    expenses = Expense.objects.all()
                    serializer = ExpenseSerializer(expenses, many=True)
                    return Response({
                        'success': True,
                        'message': "All expenses fetched successfully",
                        'data': serializer.data
                    }, status=status.HTTP_200_OK)

            return Response({
                'success': False,
                'message': "Invalid action"
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request):
        try:
            pk = request.data.get('id')
            if not pk:
                return Response({
                    'success': False,
                    'message': "Expense ID is required."
                }, status=status.HTTP_400_BAD_REQUEST)

            expense = get_object_or_404(Expense, pk=pk, is_deleted=0)
            serializer = ExpenseSerializer(expense, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    'success': True,
                    'message': "Expense updated successfully",
                    'data': serializer.data
                }, status=status.HTTP_200_OK)

            return Response({
                'success': False,
                'message': "Validation failed",
                'data': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request):
        try:
            pk = request.data.get('id')
            if not pk:
                return Response({
                    'success': False,
                    'message': "Expense ID is required."
                }, status=status.HTTP_400_BAD_REQUEST)

            expense = get_object_or_404(Expense, pk=pk,is_deleted=0)
            expense.is_deleted = 1
            expense.save()
            return Response({
                'success': True,
                'message': "Expense deleted successfully."
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class BudgetSummaryView(APIView):
    
    def post(self,request):
        budget_id = request.data.get('budget_id')
        budget = get_object_or_404(Budget, id=budget_id)
        expenses = budget.expenses.all()
        prediction = predict_budget(budget, expenses)
        return Response({
            "budget": BudgetSerializer(budget).data,
            "total_spent": prediction["total_spent"],
            "prediction": prediction
        })

