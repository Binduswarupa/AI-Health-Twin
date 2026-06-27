"""
Health Risk Prediction Module using Scikit-Learn RandomForestClassifier.
Predicts risk for: Diabetes, Obesity, Hypertension, Heart Disease.
Uses synthetic training data based on established medical risk factors.
"""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')


class HealthRiskPredictor:
    """ML-powered health risk prediction engine."""

    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        self.diseases = ['diabetes', 'obesity', 'hypertension', 'heart_disease']
        self._train_models()

    def _generate_synthetic_data(self, n_samples=2000):
        """Generate synthetic training data based on medical risk factor correlations."""
        np.random.seed(42)

        age = np.random.randint(18, 80, n_samples)
        bmi = np.random.uniform(15, 45, n_samples)
        sleep = np.random.uniform(3, 12, n_samples)
        exercise = np.random.randint(0, 8, n_samples)
        water = np.random.uniform(1, 12, n_samples)
        stress = np.random.randint(1, 11, n_samples)
        smoking = np.random.randint(0, 2, n_samples)
        alcohol = np.random.randint(0, 3, n_samples)
        diet_quality = np.random.randint(1, 11, n_samples)

        X = np.column_stack([age, bmi, sleep, exercise, water, stress, smoking, alcohol, diet_quality])

        y_diabetes = ((
            (bmi > 30).astype(float) * 0.3 +
            (age > 45).astype(float) * 0.2 +
            (exercise < 2).astype(float) * 0.15 +
            (stress > 7).astype(float) * 0.1 +
            (diet_quality < 4).astype(float) * 0.15 +
            np.random.uniform(0, 0.1, n_samples)
        ) > 0.45).astype(int)

        y_obesity = ((
            (bmi > 25).astype(float) * 0.35 +
            (exercise < 2).astype(float) * 0.2 +
            (diet_quality < 5).astype(float) * 0.2 +
            (sleep < 6).astype(float) * 0.1 +
            (stress > 6).astype(float) * 0.05 +
            np.random.uniform(0, 0.1, n_samples)
        ) > 0.45).astype(int)

        y_hypertension = ((
            (age > 40).astype(float) * 0.2 +
            (bmi > 28).astype(float) * 0.2 +
            (stress > 7).astype(float) * 0.2 +
            (smoking == 1).astype(float) * 0.15 +
            (alcohol > 1).astype(float) * 0.1 +
            (exercise < 2).astype(float) * 0.1 +
            np.random.uniform(0, 0.1, n_samples)
        ) > 0.5).astype(int)

        y_heart = ((
            (age > 50).astype(float) * 0.2 +
            (bmi > 30).astype(float) * 0.15 +
            (smoking == 1).astype(float) * 0.2 +
            (stress > 8).astype(float) * 0.15 +
            (exercise < 2).astype(float) * 0.15 +
            (alcohol > 1).astype(float) * 0.1 +
            np.random.uniform(0, 0.1, n_samples)
        ) > 0.5).astype(int)

        return X, {
            'diabetes': y_diabetes,
            'obesity': y_obesity,
            'hypertension': y_hypertension,
            'heart_disease': y_heart
        }

    def _train_models(self):
        """Train RandomForest models for each disease."""
        X, y_dict = self._generate_synthetic_data()
        X_scaled = self.scaler.fit_transform(X)

        for disease in self.diseases:
            model = RandomForestClassifier(
                n_estimators=100, max_depth=10,
                random_state=42, class_weight='balanced'
            )
            model.fit(X_scaled, y_dict[disease])
            self.models[disease] = model

    def _encode_profile(self, profile):
        """Convert health profile dict to feature array."""
        exercise_map = {
            'daily': 7, '4-6 times/week': 5, '2-3 times/week': 2.5,
            'once a week': 1, 'rarely': 0.5, 'none': 0
        }
        diet_map = {
            'balanced': 9, 'mediterranean': 9, 'vegetarian': 8, 'vegan': 7,
            'high protein': 7, 'keto': 6, 'mixed': 5, 'irregular': 3, 'junk food': 2
        }
        smoking_map = {'no': 0, 'never': 0, 'occasional': 1, 'yes': 1, 'regular': 1}
        alcohol_map = {'none': 0, 'rarely': 0, 'occasional': 1, 'moderate': 1, 'regular': 2, 'heavy': 2}

        height_m = profile.get('height', 170) / 100
        bmi = profile.get('weight', 70) / (height_m ** 2)

        return np.array([[
            profile.get('age', 30),
            bmi,
            profile.get('sleep_hours', 7),
            exercise_map.get(profile.get('exercise_frequency', 'none'), 2),
            profile.get('water_intake', 6),
            profile.get('stress_level', 5),
            smoking_map.get(str(profile.get('smoking_status', 'no')).lower(), 0),
            alcohol_map.get(str(profile.get('alcohol_consumption', 'none')).lower(), 0),
            diet_map.get(str(profile.get('diet_type', 'mixed')).lower(), 5)
        ]])

    def predict(self, profile):
        """Predict disease risks for a given health profile."""
        features = self._encode_profile(profile)
        features_scaled = self.scaler.transform(features)

        results = {}
        for disease in self.diseases:
            proba = self.models[disease].predict_proba(features_scaled)[0]
            risk_pct = round(proba[1] * 100, 1) if len(proba) > 1 else 0

            if risk_pct >= 60:
                level = 'High'
            elif risk_pct >= 30:
                level = 'Medium'
            else:
                level = 'Low'

            results[disease] = {
                'risk_percentage': risk_pct,
                'risk_level': level
            }
        return results


# Singleton instance — trained once at module load
risk_predictor = HealthRiskPredictor()
