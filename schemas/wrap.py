from pydantic import BaseModel
from typing import List, Dict, Optional

class CategoryInsight(BaseModel):
    category: str
    amount: float

class WrapSummary(BaseModel):
    month: str
    status: str  # "Overspent", "Balanced", "Saved Well"
    total_salary: float
    total_spent: float
    total_saved: float
    savings_percentage: float

class TopCategories(BaseModel):
    highest_spend: CategoryInsight
    lowest_spend: CategoryInsight

class CategoryAnalysis(BaseModel):
    overspent_categories: List[str]
    saved_categories: List[str]

class Trends(BaseModel):
    spending_trend: str  # "increased", "decreased", "stable"
    savings_trend: str   # "increased", "decreased", "stable"
    spending_diff_percentage: float
    savings_diff_percentage: float

class MonthlyWrapResponse(BaseModel):
    user_id: str
    summary: WrapSummary
    top_categories: TopCategories
    category_insights: CategoryAnalysis
    trends: Trends