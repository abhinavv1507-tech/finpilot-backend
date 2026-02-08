from database import db
from datetime import datetime, timedelta

def get_monthly_data(user_id: str, year: int, month: int):
    # Helper to calculate start and end dates for a month
    start_date = f"{year}-{month:02d}-01"
    
    # Calculate end date (start of next month)
    if month == 12:
        next_month_year = year + 1
        next_month = 1
    else:
        next_month_year = year
        next_month = month + 1
    end_date = f"{next_month_year}-{next_month:02d}-01"

    # Fetch Salary
    salary_ref = db.collection("salaries").where("user_id", "==", user_id).where("month", "==", f"{year}-{month:02d}").limit(1).stream()
    salary_amt = 0
    for doc in salary_ref:
        salary_amt = doc.to_dict().get("amount", 0)

    # Fetch Transactions
    # Note: In a real app, use a composite index on 'user_id' and 'date'
    # For hackathon, filtering in python is fine if data is small
    txns = db.collection("transactions").where("user_id", "==", user_id).stream()
    
    total_spent = 0
    category_map = {}

    for doc in txns:
        t = doc.to_dict()
        t_date = t.get("date", "")
        if t_date >= start_date and t_date < end_date and t.get("type") == "debit":
            amt = t.get("amount", 0)
            cat = t.get("category", "misc")
            total_spent += amt
            category_map[cat] = category_map.get(cat, 0) + amt

    return salary_amt, total_spent, category_map

def generate_monthly_wrap(user_id: str, year: int, month: int):
    # 1. Get Current Month Data
    cur_salary, cur_spent, cur_cats = get_monthly_data(user_id, year, month)
    
    # 2. Get Previous Month Data (for trends)
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    prev_salary, prev_spent, prev_cats = get_monthly_data(user_id, prev_year, prev_month)

    # 3. Calculate Summary Status
    cur_saved = cur_salary - cur_spent
    savings_pct = (cur_saved / cur_salary * 100) if cur_salary > 0 else 0
    
    if cur_spent > cur_salary:
        status = "Overspent"
    elif cur_spent > (cur_salary * 0.9):
        status = "Balanced"
    else:
        status = "Saved Well"

    # 4. Analyze Categories
    if cur_cats:
        highest_cat = max(cur_cats, key=cur_cats.get)
        lowest_cat = min(cur_cats, key=cur_cats.get)
    else:
        highest_cat, lowest_cat = "None", "None"

    # Need allocation data to determine overspent/saved categories
    # Fetching allocation for the month
    alloc_ref = db.collection("allocations").where("user_id", "==", user_id).where("month", "==", f"{year}-{month:02d}").limit(1).stream()
    allocations = {}
    for doc in alloc_ref:
        allocations = doc.to_dict().get("categories", {})

    overspent_cats = []
    saved_cats = []
    
    for cat, spent in cur_cats.items():
        allocated = allocations.get(cat, 0)
        if allocated > 0:
            if spent > allocated:
                overspent_cats.append(cat)
            else:
                saved_cats.append(cat)

    # 5. Calculate Trends
    spend_diff = cur_spent - prev_spent
    if spend_diff > 0:
        spend_trend = "increased"
    elif spend_diff < 0:
        spend_trend = "decreased"
    else:
        spend_trend = "stable"

    # Avoid division by zero
    spend_diff_pct = (abs(spend_diff) / prev_spent * 100) if prev_spent > 0 else 0.0

    cur_saved = cur_salary - cur_spent
    prev_saved = prev_salary - prev_spent
    save_diff = cur_saved - prev_saved
    
    if save_diff > 0:
        save_trend = "increased"
    elif save_diff < 0:
        save_trend = "decreased"
    else:
        save_trend = "stable"
        
    save_diff_pct = (abs(save_diff) / abs(prev_saved) * 100) if prev_saved != 0 else 0.0

    # 6. Construct Response
    return {
        "user_id": user_id,
        "summary": {
            "month": f"{year}-{month:02d}",
            "status": status,
            "total_salary": cur_salary,
            "total_spent": cur_spent,
            "total_saved": cur_saved,
            "savings_percentage": round(savings_pct, 1)
        },
        "top_categories": {
            "highest_spend": {"category": highest_cat, "amount": cur_cats.get(highest_cat, 0)},
            "lowest_spend": {"category": lowest_cat, "amount": cur_cats.get(lowest_cat, 0)}
        },
        "category_insights": {
            "overspent_categories": overspent_cats,
            "saved_categories": saved_cats
        },
        "trends": {
            "spending_trend": spend_trend,
            "savings_trend": save_trend,
            "spending_diff_percentage": round(spend_diff_pct, 1),
            "savings_diff_percentage": round(save_diff_pct, 1)
        }
    }