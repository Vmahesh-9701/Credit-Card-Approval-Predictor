# Credit Card Approval Predictor

An intelligent, full-stack machine learning web application that predicts the approval or rejection of credit card applications. Built using Python, Flask, Scikit-Learn, and SQLite, with a premium glassmorphic dashboard UI styled with Custom CSS and Chart.js.

## 🚀 Features
* **Interactive Dashboard**: Displays real-time metrics including total processed applications, approval rate (%), and income category distributions.
* **Predictive AI Classifier**: Employs an optimized Random Forest Classifier trained on a dataset of card applicants to calculate risk index (delinquency probability).
* **SQLite Predictions Log**: Persists past prediction requests in a local SQL database.
* **Search & Filters**: History page includes instant reactive filtering to query records by applicant name or outcome.
* **Premium Glassmorphic Theme**: Sleek dark slate layout with vibrant glowing accents and responsive grid panels.

## 🛠️ Tech Stack
* **Frontend**: HTML5, Vanilla CSS, FontAwesome, Chart.js
* **Backend**: Flask
* **Machine Learning**: Scikit-Learn, XGBoost, Pandas, NumPy, Joblib
* **Database**: SQLite3

## 📊 Model Training & Evaluation
We compared multiple classification models. The **Random Forest Classifier** was selected for its high accuracy:
* **Logistic Regression**: 58.12% accuracy
* **Decision Tree**: 76.66% accuracy
* **Random Forest**: 94.73% accuracy (Selected)
* **XGBoost**: 94.53% accuracy

*Note: Delinquency risk is defined as being 60+ days past due on payments. Class weights were adjusted to mitigate the high imbalance (~98.3% Good, 1.7% Risky).*

## 💻 Local Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Vmahesh-9701/Credit-Card-Approval-Predictor.git
   cd Credit-Card-Approval-Predictor
   ```

2. **Set up virtual environment & dependencies**:
   ```bash
   python -m venv venv
   # Activate on Windows:
   .\venv\Scripts\activate
   # Activate on Linux/macOS:
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

3. **Initialize Database & Seed Mock Data**:
   The application initializes the SQLite database (`history.db`) automatically and seeds it with mock data on the first run.

4. **Launch Flask Server**:
   ```bash
   python app.py
   ```
   Open your browser and navigate to **http://127.0.0.1:5000**.
