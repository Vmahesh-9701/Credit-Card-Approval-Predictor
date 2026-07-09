import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'history.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            applicant_name TEXT NOT NULL,
            gender TEXT NOT NULL,
            car_owner TEXT NOT NULL,
            realty_owner TEXT NOT NULL,
            children INTEGER NOT NULL,
            income REAL NOT NULL,
            income_type TEXT NOT NULL,
            education TEXT NOT NULL,
            family_status TEXT NOT NULL,
            housing_type TEXT NOT NULL,
            age REAL NOT NULL,
            years_employed REAL NOT NULL,
            occupation TEXT NOT NULL,
            family_members INTEGER NOT NULL,
            probability REAL NOT NULL,
            prediction INTEGER NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    seed_db()

def seed_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM predictions')
    count = cursor.fetchone()[0]
    if count == 0:
        seeds = [
            ("John Doe", "M", "Y", "Y", 0, 85000.0, "Working", "Higher education", "Married", "House / apartment", 34.0, 6.5, "Managers", 2, 0.015, 0),
            ("Alice Smith", "F", "N", "Y", 1, 45000.0, "Working", "Secondary / secondary special", "Single / not married", "Rented apartment", 28.0, 1.2, "Sales staff", 2, 0.045, 0),
            ("Bob Johnson", "M", "N", "N", 0, 22000.0, "Working", "Secondary / secondary special", "Married", "Rented apartment", 22.0, 0.5, "Laborers", 2, 0.78, 1),
            ("Elena Rostova", "F", "Y", "N", 2, 120000.0, "Commercial associate", "Higher education", "Civil marriage", "House / apartment", 40.0, 12.0, "Accountants", 4, 0.005, 0),
            ("David Miller", "M", "N", "Y", 0, 15000.0, "Pensioner", "Secondary / secondary special", "Widow", "House / apartment", 67.0, 0.0, "Other", 1, 0.88, 1)
        ]
        cursor.executemany('''
            INSERT INTO predictions (
                applicant_name, gender, car_owner, realty_owner, children, income,
                income_type, education, family_status, housing_type, age, years_employed,
                occupation, family_members, probability, prediction
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', seeds)
        conn.commit()
    conn.close()


def insert_prediction(name, gender, car_owner, realty_owner, children, income, 
                      income_type, education, family_status, housing_type, 
                      age, years_employed, occupation, family_members, probability, prediction):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO predictions (
            applicant_name, gender, car_owner, realty_owner, children, income,
            income_type, education, family_status, housing_type, age, years_employed,
            occupation, family_members, probability, prediction
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        name, gender, car_owner, realty_owner, children, income,
        income_type, education, family_status, housing_type, age, years_employed,
        occupation, family_members, probability, int(prediction)
    ))
    conn.commit()
    conn.close()

def get_all_predictions():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM predictions ORDER BY timestamp DESC')
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_summary_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total count
    cursor.execute('SELECT COUNT(*) FROM predictions')
    total = cursor.fetchone()[0]
    
    if total == 0:
        conn.close()
        return {
            'total': 0,
            'approved': 0,
            'rejected': 0,
            'approval_rate': 0.0,
            'avg_income': 0.0
        }
    
    # Count of Approved (prediction = 0)
    cursor.execute('SELECT COUNT(*) FROM predictions WHERE prediction = 0')
    approved = cursor.fetchone()[0]
    
    # Count of Rejected (prediction = 1)
    cursor.execute('SELECT COUNT(*) FROM predictions WHERE prediction = 1')
    rejected = cursor.fetchone()[0]
    
    # Average Income
    cursor.execute('SELECT AVG(income) FROM predictions')
    avg_income = cursor.fetchone()[0] or 0.0
    
    approval_rate = (approved / total) * 100
    
    conn.close()
    return {
        'total': total,
        'approved': approved,
        'rejected': rejected,
        'approval_rate': round(approval_rate, 2),
        'avg_income': round(avg_income, 2)
    }
