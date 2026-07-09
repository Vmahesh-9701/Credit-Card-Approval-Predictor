import os
import joblib
import pandas as pd
import numpy as np
from flask import Flask, render_template, request, redirect, url_for, jsonify
import database

app = Flask(__name__)

# Ensure database is initialized on startup
database.init_db()

# Load ML pipeline artifacts
MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')
model = joblib.load(os.path.join(MODELS_DIR, 'model.pkl'))
scaler = joblib.load(os.path.join(MODELS_DIR, 'scaler.pkl'))
encoders = joblib.load(os.path.join(MODELS_DIR, 'encoders.pkl'))
features = joblib.load(os.path.join(MODELS_DIR, 'features.pkl'))

@app.route('/')
def index():
    stats = database.get_summary_stats()
    records = database.get_all_predictions()
    
    # Process income type distribution for Chart.js
    income_counts_dict = {}
    for row in records:
        inc_type = row['income_type']
        income_counts_dict[inc_type] = income_counts_dict.get(inc_type, 0) + 1
        
    income_labels = list(income_counts_dict.keys())
    income_counts = list(income_counts_dict.values())
    
    return render_template(
        'index.html', 
        stats=stats, 
        income_labels=income_labels, 
        income_counts=income_counts
    )

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if request.method == 'GET':
        return render_template('predict.html', form_data={})
    
    # Retrieve form fields
    name = request.form.get('applicant_name', '').strip()
    gender = request.form.get('gender', 'F')
    car_owner = request.form.get('car_owner', 'N')
    realty_owner = request.form.get('realty_owner', 'N')
    income = request.form.get('income', '')
    income_type = request.form.get('income_type', 'Working')
    education = request.form.get('education', 'Secondary / secondary special')
    family_status = request.form.get('family_status', 'Married')
    housing_type = request.form.get('housing_type', 'House / apartment')
    occupation = request.form.get('occupation', 'Other')
    children = request.form.get('children', '0')
    family_members = request.form.get('family_members', '1')
    age = request.form.get('age', '')
    employment_status = request.form.get('employment_status', '1')
    years_employed = request.form.get('years_employed', '0')

    # Store inputs to re-populate form if validation fails
    form_data = request.form.to_dict()

    # Server-side validation
    try:
        if not name:
            raise ValueError("Applicant Name cannot be blank.")
        
        income_val = float(income)
        if income_val <= 0:
            raise ValueError("Annual Income must be a positive number.")
            
        children_val = int(children)
        if children_val < 0:
            raise ValueError("Children count cannot be negative.")
            
        family_members_val = int(family_members)
        if family_members_val < children_val + 1:
            raise ValueError("Family size must be at least children count plus 1 (applicant).")
            
        age_val = float(age)
        if age_val < 18 or age_val > 100:
            raise ValueError("Age must be between 18 and 100.")
            
        if employment_status == '0':
            years_employed_val = 0.0
            unemployed_val = 1
        else:
            years_employed_val = float(years_employed)
            if years_employed_val < 0:
                raise ValueError("Years employed cannot be negative.")
            unemployed_val = 0
            
    except ValueError as e:
        return render_template('predict.html', error=str(e), form_data=form_data)

    # 4. Prepare input row for ML inference
    input_dict = {
        'CODE_GENDER': gender,
        'FLAG_OWN_CAR': car_owner,
        'FLAG_OWN_REALTY': realty_owner,
        'CNT_CHILDREN': float(children_val),
        'AMT_INCOME_TOTAL': float(income_val),
        'NAME_INCOME_TYPE': income_type,
        'NAME_EDUCATION_TYPE': education,
        'NAME_FAMILY_STATUS': family_status,
        'NAME_HOUSING_TYPE': housing_type,
        'FLAG_WORK_PHONE': 0, # Defaulting model flags not present in form
        'FLAG_PHONE': 0,
        'FLAG_EMAIL': 0,
        'OCCUPATION_TYPE': occupation,
        'CNT_FAM_MEMBERS': float(family_members_val),
        'AGE': float(age_val),
        'UNEMPLOYED': unemployed_val,
        'YEARS_EMPLOYED': float(years_employed_val)
    }

    # Encode categorical columns in the dictionary first
    encoded_dict = input_dict.copy()
    for col, encoder in encoders.items():
        if col in encoded_dict:
            val = str(encoded_dict[col])
            if val not in encoder.classes_:
                val_to_use = 'Other' if 'Other' in encoder.classes_ else encoder.classes_[0]
            else:
                val_to_use = val
            encoded_dict[col] = int(encoder.transform([val_to_use])[0])

    # Convert to DataFrame
    input_df = pd.DataFrame([encoded_dict])


    # Scale numerical columns
    numerical_cols = ['CNT_CHILDREN', 'AMT_INCOME_TOTAL', 'CNT_FAM_MEMBERS', 'AGE', 'YEARS_EMPLOYED']
    input_df[numerical_cols] = scaler.transform(input_df[numerical_cols])

    # Reorder columns to match features pkl exactly
    input_df = input_df[features]

    # Predict approval and risk probability
    # Recall target meaning: 1 is Bad/Delinquent (Reject), 0 is Good (Approve)
    prediction = int(model.predict(input_df)[0])
    prob_bad = float(model.predict_proba(input_df)[0][1])

    # Log inside the database
    database.insert_prediction(
        name=name,
        gender=gender,
        car_owner=car_owner,
        realty_owner=realty_owner,
        children=children_val,
        income=income_val,
        income_type=income_type,
        education=education,
        family_status=family_status,
        housing_type=housing_type,
        age=age_val,
        years_employed=years_employed_val,
        occupation=occupation,
        family_members=family_members_val,
        probability=prob_bad,
        prediction=prediction
    )

    # Render Result Display
    return render_template(
        'result.html',
        name=name,
        gender=gender,
        age=age_val,
        income=income_val,
        income_type=income_type,
        years_employed=years_employed_val,
        education=education,
        family_status=family_status,
        housing_type=housing_type,
        occupation=occupation,
        probability=prob_bad,
        prediction=prediction
    )

@app.route('/history')
def history():
    records = database.get_all_predictions()
    return render_template('history.html', records=records)

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
