import pandas as pd
data = pd.read_csv('app/data/food_calories.csv', encoding='cp1251')  # или 'cp1252'
data.to_csv('app/data/food_calories.csv', index=False, encoding='utf-8-sig')