import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sqlite3
from services.market_prediction_service import market_prediction_service

conn = sqlite3.connect('database/crop_health.db')
cursor = conn.cursor()

print('=== CROP PROFILES & DATABASE BASELINE ===')
for crop, prof in market_prediction_service.crop_market_profiles.items():
    cursor.execute('''
        SELECT COUNT(*), COUNT(DISTINCT market_name), COUNT(DISTINCT state_name),
               MIN(min_price), AVG(modal_price), MAX(max_price), COUNT(DISTINCT price_date), MIN(price_date)
        FROM market_prices WHERE crop_name = ?;
    ''', (crop,))
    row = cursor.fetchone()
    print(f"Crop: {crop}")
    print(f"  Primary Market Profile: {prof['primary_market']} ({prof['state']}), Shelf Life: {prof['shelf_life_days']} days")
    print(f"  DB Records: {row[0]}, Mandis: {row[1]}, States: {row[2]}, Distinct Dates: {row[6]} ({row[7]})")
    avg_m = f"₹{row[4]:.1f}" if row[4] else "N/A"
    print(f"  DB Price Range: Min ₹{row[3]} | Avg Modal {avg_m} | Max ₹{row[5]}")

conn.close()
