import pandas as pd
import os
from typing import Optional

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/food_calories.csv")
_calorie_df = None

def load_local_db():
    global _calorie_df
    if _calorie_df is None:
        _calorie_df = pd.read_csv(DATA_PATH)

def search_local(food_name: str) -> Optional[float]:
    load_local_db()
    match = _calorie_df[_calorie_df['food_name'].str.lower() == food_name.lower()]
    if not match.empty:
        return float(match.iloc[0]['calories_per_100g'])
    return None

def get_calories(food_name: str) -> Optional[dict]:
    cal = search_local(food_name)
    if cal is not None:
        return {"calories_per_100g": cal, "source": "local"}
    return None