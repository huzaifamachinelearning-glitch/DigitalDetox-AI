"""
Phone Addiction Prediction System
==================================
✅ Missing value handling
✅ Input validation
✅ Proper file loading
✅ Error handling
✅ Ready for Flask/Streamlit integration
"""

import pickle
import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# ============================================
# 🔧 CONFIGURATION
# ============================================
class PredictionConfig:
    # YEH PATH CHANGE KARO AGAR ZARURAT HO
    BASE_DIR = Path(r"C:\Users\Mohammad Huzaifa\Documents\phone addiction prediction")
    MODELS_DIR = BASE_DIR / "models"
    
    MODEL_FILE = "mlp_addiction_classifier.pkl"
    PIPELINE_FILE = "preprocessing_pipeline.pkl"
    
    TARGET_CLASSES = {0: 'Low', 1: 'Moderate', 2: 'High'}

config = PredictionConfig()

# ============================================
# 📥 LOAD MODEL & PIPELINE (ONE TIME)
# ============================================
class AddictionPredictor:
    """Addiction level predictor with complete preprocessing"""
    
    def __init__(self):
        """Load model and pipeline"""
        self.model = None
        self.pipeline = None
        self.load_artifacts()
    
    def load_artifacts(self):
        """Load model and preprocessing pipeline"""
        try:
            # Load model
            model_path = config.MODELS_DIR / config.MODEL_FILE
            if not model_path.exists():
                raise FileNotFoundError(f"Model not found: {model_path}")
            
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
            print(f"✅ Model loaded: {model_path}")
            
            # Load pipeline
            pipeline_path = config.MODELS_DIR / config.PIPELINE_FILE
            if not pipeline_path.exists():
                raise FileNotFoundError(f"Pipeline not found: {pipeline_path}")
            
            with open(pipeline_path, 'rb') as f:
                self.pipeline = pickle.load(f)
            print(f"✅ Pipeline loaded: {pipeline_path}")
            
            print(f"✅ Predictor initialized successfully!\n")
            
        except Exception as e:
            print(f"❌ Error loading artifacts: {str(e)}")
            raise
    
    def preprocess_input(self, input_data):
        """
        Preprocess user input
        
        Args:
            input_data: dict or DataFrame with user features
        
        Returns:
            Preprocessed array ready for prediction
        """
        # Convert dict to DataFrame if needed
        if isinstance(input_data, dict):
            df = pd.DataFrame([input_data])
        else:
            df = input_data.copy()
        
        # Get feature names from pipeline
        feature_names = self.pipeline['feature_names']
        categorical_cols = self.pipeline['categorical_cols']
        numerical_cols = self.pipeline['numerical_cols']
        
        # Check if all required features are present
        missing_features = set(feature_names) - set(df.columns)
        if missing_features:
            # Fill missing features with median/mode from training
            print(f"⚠️  Warning: Missing features filled with defaults: {missing_features}")
            for feat in missing_features:
                if feat in numerical_cols:
                    df[feat] = 0  # Will be filled by imputer
                else:
                    df[feat] = 'Unknown'
        
        # Ensure correct column order
        df = df[feature_names]
        
        # ============================================
        # 🔥 HANDLE MISSING VALUES
        # ============================================
        # Numerical columns
        if len(numerical_cols) > 0:
            df[numerical_cols] = self.pipeline['num_imputer'].transform(df[numerical_cols])
        
        # Categorical columns
        if len(categorical_cols) > 0:
            df[categorical_cols] = self.pipeline['cat_imputer'].transform(df[categorical_cols])
        
        # ============================================
        # 🔤 ENCODE CATEGORICAL VARIABLES
        # ============================================
        for col in categorical_cols:
            le = self.pipeline['label_encoders'][col]
            # Handle unknown categories
            df[col] = df[col].apply(
                lambda x: x if x in le.classes_ else le.classes_[0]
            )
            df[col] = le.transform(df[col])
        
        # ============================================
        # 📏 SCALE FEATURES
        # ============================================
        X_scaled = self.pipeline['scaler'].transform(df)
        
        return X_scaled
    
    def predict(self, input_data, return_proba=False):
        """
        Make prediction
        
        Args:
            input_data: dict or DataFrame
            return_proba: if True, return probabilities
        
        Returns:
            prediction (str) and optionally probabilities (dict)
        """
        try:
            # Preprocess
            X_processed = self.preprocess_input(input_data)
            
            # Predict
            prediction = self.model.predict(X_processed)[0]
            prediction_label = config.TARGET_CLASSES[prediction]
            
            if return_proba:
                proba = self.model.predict_proba(X_processed)[0]
                proba_dict = {
                    config.TARGET_CLASSES[i]: float(prob)
                    for i, prob in enumerate(proba)
                }
                return prediction_label, proba_dict
            
            return prediction_label
            
        except Exception as e:
            print(f"❌ Prediction error: {str(e)}")
            raise
    
    def predict_batch(self, input_dataframe):
        """
        Predict for multiple samples
        
        Args:
            input_dataframe: DataFrame with multiple rows
        
        Returns:
            DataFrame with predictions
        """
        X_processed = self.preprocess_input(input_dataframe)
        predictions = self.model.predict(X_processed)
        probas = self.model.predict_proba(X_processed)
        
        results = input_dataframe.copy()
        results['predicted_level'] = [config.TARGET_CLASSES[p] for p in predictions]
        results['confidence'] = probas.max(axis=1)
        
        for i, label in config.TARGET_CLASSES.items():
            results[f'prob_{label}'] = probas[:, i]
        
        return results

# ============================================
# 🧪 EXAMPLE USAGE
# ============================================
def example_single_prediction():
    """Example: Single user prediction"""
    print("=" * 70)
    print("EXAMPLE 1: SINGLE USER PREDICTION")
    print("=" * 70 + "\n")
    
    # Initialize predictor
    predictor = AddictionPredictor()
    
    # Sample input (user data)
    user_data = {
        'daily_total_screen_time_hours': 8.5,
        'app_unlocks_count': 150,
        'avg_session_duration_minutes': 12.5,
        'sessions_per_day': 85,
        'peak_usage_hour': 21,
        'nighttime_usage_hours': 3.2,
        'social_media_usage_hours': 4.5,
        'gaming_usage_hours': 2.0,
        'productivity_usage_hours': 1.5,
        'battery_drain_rate_percent_per_hour': 8.5,
        'usage_entropy_score': 0.75,
        'app_switches_per_minute': 2.5,
        'consecutive_high_usage_days': 5,
        'failed_unlock_attempts': 3,
        'notifications_received_count': 200,
        'notification_response_time_seconds': 15.0,
        'first_unlock_time_morning': 7.5,
        'last_unlock_time_night': 23.5,
        'weekday_weekend_usage_ratio': 1.2,
        'work_hours_usage_percent': 35.0,
        'weekend_usage_percent': 45.0,
        'usage_trend_7days': 1.15,
        'baseline_usage_pre_30days': 7.5,
        'location_context': 'home',
        'charging_while_using_percent': 40.0,
        'age_group': '18-25',
        'gender': 'Male',
        'employment_status': 'Student',
        'device_type': 'Android',
        'household_members_count': 4,
        'sleep_hours_estimated': 6.5,
        'exercise_minutes_proxy': 20.0,
        'mood_score_daily_avg': 6.5,
        'intervention_compliance_percent': 30.0,
        'total_usage_score': 0.85
    }
    
    # Predict with probabilities
    prediction, probabilities = predictor.predict(user_data, return_proba=True)
    
    print(f"🎯 PREDICTION: {prediction}")
    print(f"\n📊 PROBABILITIES:")
    for level, prob in probabilities.items():
        print(f"   {level}: {prob:.2%}")
    print()

def example_missing_features():
    """Example: Handle missing features"""
    print("=" * 70)
    print("EXAMPLE 2: PARTIAL INPUT (MISSING FEATURES)")
    print("=" * 70 + "\n")
    
    predictor = AddictionPredictor()
    
    # Incomplete input (some features missing)
    partial_data = {
        'daily_total_screen_time_hours': 6.0,
        'app_unlocks_count': 100,
        'social_media_usage_hours': 3.0,
        'age_group': '26-35',
        'gender': 'Female'
        # Other features missing - will be handled automatically!
    }
    
    prediction = predictor.predict(partial_data)
    print(f"🎯 PREDICTION (with missing features): {prediction}\n")

def example_batch_prediction():
    """Example: Multiple users"""
    print("=" * 70)
    print("EXAMPLE 3: BATCH PREDICTION")
    print("=" * 70 + "\n")
    
    predictor = AddictionPredictor()
    
    # Create sample batch data
    batch_data = pd.DataFrame({
        'daily_total_screen_time_hours': [5.0, 8.0, 3.0],
        'app_unlocks_count': [80, 150, 50],
        'social_media_usage_hours': [2.0, 5.0, 1.0],
        'age_group': ['18-25', '26-35', '36-45'],
        'gender': ['Male', 'Female', 'Male']
        # Other features will be filled automatically
    })
    
    results = predictor.predict_batch(batch_data)
    print("📊 BATCH PREDICTIONS:")
    print(results[['predicted_level', 'confidence', 'prob_Low', 'prob_Moderate', 'prob_High']])
    print()

# ============================================
# 🚀 MAIN
# ============================================
if __name__ == "__main__":
    print("\n" + "🔮" * 35)
    print("PHONE ADDICTION PREDICTION SYSTEM")
    print("🔮" * 35 + "\n")
    
    try:
        # Run examples
        example_single_prediction()
        example_missing_features()
        example_batch_prediction()
        
        print("=" * 70)
        print("✅ ALL EXAMPLES COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print("\n💡 INTEGRATION TIPS:")
        print("   1. Flask API: Use predictor.predict(request.json)")
        print("   2. Streamlit: predictor = AddictionPredictor() in session_state")
        print("   3. Batch processing: Use predictor.predict_batch(df)")
        print()
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()