# finance/utils.py
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date, timedelta
import math

def to_float(d):
    try:
        return float(d)
    except (TypeError, InvalidOperation):
        return 0.0

def predict_budget(budget, expenses_qs, today=None):
    """
    budget: Budget instance
    expenses_qs: queryset/list of Expense objects in the budget period
    returns: dict with fields: daily_avg, predicted_end_total, will_overshoot,
             overshoot_amount, predicted_cross_date (ISO string or None), message
    """
    today = today or date.today()
    period_start = budget.start_date
    period_end = budget.end_date

    # cap analysis_end as min(today, period_end)
    analysis_end = min(today, period_end)

    total_spent = sum((e.amount for e in expenses_qs if e.date <= analysis_end), Decimal('0.00'))
    # days passed including start date
    days_passed = (analysis_end - period_start).days + 1
    if days_passed <= 0:
        return {
            'daily_avg': 0.0,
            'predicted_end_total': float(total_spent),
            'will_overshoot': False,
            'overshoot_amount': 0.0,
            'predicted_cross_date': None,
            'message': 'Budget period has not started yet.'
        }

    # daily average spent so far
    daily_avg = to_float(total_spent) / days_passed

    total_days = (period_end - period_start).days + 1
    remaining_days = max(0, total_days - days_passed)

    predicted_end_total = to_float(total_spent) + daily_avg * remaining_days

    will_overshoot = predicted_end_total > float(budget.amount)
    overshoot_amount = max(0.0, predicted_end_total - float(budget.amount))

    predicted_cross_date = None
    if daily_avg > 0:
        # compute how many days from start it takes to reach budget
        days_to_budget_from_start = float(budget.amount) / daily_avg
        # if days_to_budget_from_start is <= days_passed, we already crossed (or equal)
        if days_to_budget_from_start <= days_passed:
            # find first date when running total >= budget
            # iterate day by day using cumulative sum (simple approach)
            cumulative = 0.0
            # Build a dict {date: sum_for_date} from expenses_qs for efficiency
            day_sums = {}
            for e in expenses_qs:
                if e.date >= period_start and e.date <= analysis_end:
                    day_sums.setdefault(e.date, 0.0)
                    day_sums[e.date] += to_float(e.amount)
            current_date = period_start
            while current_date <= analysis_end:
                cumulative += day_sums.get(current_date, 0.0)
                if cumulative >= float(budget.amount):
                    predicted_cross_date = current_date.isoformat()
                    break
                current_date += timedelta(days=1)
        else:
            # projected cross date in future (may be after analysis_end)
            # days_from_start is fractional; take ceiling to pick the day when it crosses
            days_from_start = math.ceil(days_to_budget_from_start)
            predicted_date = period_start + timedelta(days=days_from_start - 1)
            predicted_cross_date = predicted_date.isoformat()

    # human readable message
    message = ''
    if will_overshoot:
        if predicted_cross_date:
            # extract day month
            message = f'At this rate you will exceed the budget on {predicted_cross_date}.'
        else:
            message = f"At this rate the predicted month-end total is ₹{predicted_end_total:.2f}, which exceeds the budget of ₹{float(budget.amount):.2f}."
    else:
        message = f"At this rate your projected spend by {period_end.isoformat()} is ₹{predicted_end_total:.2f}. You are within budget."

    return {
        'daily_avg': round(daily_avg, 2),
        'predicted_end_total': round(predicted_end_total, 2),
        'will_overshoot': will_overshoot,
        'overshoot_amount': round(overshoot_amount, 2),
        'predicted_cross_date': predicted_cross_date,
        'message': message
    }
