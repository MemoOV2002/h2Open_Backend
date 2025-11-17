"""
E. coli Prediction Models
Based on Charles River Watershed Association models (2025)
"""

import numpy as np
from datetime import datetime
from typing import Dict, Optional


class EcoliPredictor:
    """
    Predicts E. coli levels for different reaches of the Charles River
    Based on CRWA 2025 models from the flagging program
    """
    
    # Threshold for safe boating (cfu/100mL)
    THRESHOLD = 635
    
    def __init__(self):
        """Initialize the E. coli predictor"""
        self.prediction_history = []
    
    def predict_reach_2(self, 
                       rainfall_12h: float,
                       humidity_3d: float,
                       days_since_rain: float,
                       gage_height: float,
                       pressure_3d: float) -> Dict:
        """
        Predict E. coli for Reach 2 (Watertown area)
        
        Formula: Y = 0.9389A + 0.0332B – 0.0472C + 0.5551D – 1.1752E + 34.469
        
        Args:
            rainfall_12h (A): Rainfall in previous 12 hours (inches)
            humidity_3d (B): Average relative humidity over last 3 days (%)
            days_since_rain (C): Days since last rainfall
            gage_height (D): Daily average gage height (ft)
            pressure_3d (E): Average barometric pressure over last 3 days (inHg)
        
        Returns:
            Dictionary with prediction results
        """
        Y = (0.9389 * rainfall_12h + 
             0.0332 * humidity_3d - 
             0.0472 * days_since_rain + 
             0.5551 * gage_height - 
             1.1752 * pressure_3d + 
             34.469)
        
        return self._format_prediction('Reach 2', Y, {
            'rainfall_12h': rainfall_12h,
            'humidity_3d': humidity_3d,
            'days_since_rain': days_since_rain,
            'gage_height': gage_height,
            'pressure_3d': pressure_3d
        })
    
    def predict_reach_3(self,
                       streamflow_12h: float,
                       rainfall_24h: float,
                       humidity_3d: float,
                       dew_point: float,
                       streamflow_12h_avg: float) -> Dict:
        """
        Predict E. coli for Reach 3 (Cambridge area)
        
        Formula: Y = 0.0022F + 0.7291G + 0.05B – 0.0259H + 0.3765F - 0.1277
        
        Args:
            streamflow_12h (F): Average streamflow in previous 12 hours (cfs)
            rainfall_24h (G): Rainfall in previous 24 hours (inches)
            humidity_3d (B): Average relative humidity over last 3 days (%)
            dew_point (H): Hourly average dew point (°F)
            streamflow_12h_avg (F): Average streamflow (same as first param)
        
        Returns:
            Dictionary with prediction results
        """
        Y = (0.0022 * streamflow_12h + 
             0.7291 * rainfall_24h + 
             0.05 * humidity_3d - 
             0.0259 * dew_point + 
             0.3765 * streamflow_12h_avg - 
             0.1277)
        
        return self._format_prediction('Reach 3', Y, {
            'streamflow_12h': streamflow_12h,
            'rainfall_24h': rainfall_24h,
            'humidity_3d': humidity_3d,
            'dew_point': dew_point
        })
    
    def predict_reach_4(self,
                       rainfall_12h: float,
                       humidity_3d: float,
                       dew_point: float,
                       gage_height: float,
                       streamflow_daily: float) -> Dict:
        """
        Predict E. coli for Reach 4 (Boston University area)
        
        Formula: Y = 0.9738A + 0.0394B – 0.023H + 0.5763D + 0.0006I – 0.765
        
        Args:
            rainfall_12h (A): Rainfall in previous 12 hours (inches)
            humidity_3d (B): Average relative humidity over last 3 days (%)
            dew_point (H): Hourly average dew point (°F)
            gage_height (D): Daily average gage height (ft)
            streamflow_daily (I): Daily average streamflow (cfs)
        
        Returns:
            Dictionary with prediction results
        """
        Y = (0.9738 * rainfall_12h + 
             0.0394 * humidity_3d - 
             0.023 * dew_point + 
             0.5763 * gage_height + 
             0.0006 * streamflow_daily - 
             0.765)
        
        return self._format_prediction('Reach 4', Y, {
            'rainfall_12h': rainfall_12h,
            'humidity_3d': humidity_3d,
            'dew_point': dew_point,
            'gage_height': gage_height,
            'streamflow_daily': streamflow_daily
        })
    
    def predict_reach_5(self,
                       streamflow_12h: float,
                       temp_3d: float,
                       rainfall_24h: float,
                       days_since_rain: float,
                       par_3d: float) -> Dict:
        """
        Predict E. coli for Reach 5 (Boston Harbor area)
        
        Formula: Y = 0.003F – 0.0602J + 1.4757G – 0.0313C – 0.0104K + 7.8395
        
        Args:
            streamflow_12h (F): Average streamflow in previous 12 hours (cfs)
            temp_3d (J): Average air temperature over last 3 days (°F)
            rainfall_24h (G): Rainfall in previous 24 hours (inches)
            days_since_rain (C): Days since last rainfall
            par_3d (K): Average Photosynthetic Active Radiation over last 3 days
        
        Returns:
            Dictionary with prediction results
        """
        Y = (0.003 * streamflow_12h - 
             0.0602 * temp_3d + 
             1.4757 * rainfall_24h - 
             0.0313 * days_since_rain - 
             0.0104 * par_3d + 
             7.8395)
        
        return self._format_prediction('Reach 5', Y, {
            'streamflow_12h': streamflow_12h,
            'temp_3d': temp_3d,
            'rainfall_24h': rainfall_24h,
            'days_since_rain': days_since_rain,
            'par_3d': par_3d
        })
    
    def _format_prediction(self, reach: str, predicted_value: float, 
                          inputs: Dict) -> Dict:
        """
        Format prediction results
        
        Args:
            reach: Reach identifier
            predicted_value: Predicted E. coli level
            inputs: Input variables used
        
        Returns:
            Formatted prediction dictionary
        """
        is_safe = predicted_value < self.THRESHOLD
        flag_color = 'BLUE' if is_safe else 'RED'
        
        result = {
            'reach': reach,
            'timestamp': datetime.now().isoformat(),
            'predicted_ecoli_cfu': round(predicted_value, 2),
            'threshold_cfu': self.THRESHOLD,
            'is_safe': is_safe,
            'flag_color': flag_color,
            'safety_margin': round(self.THRESHOLD - predicted_value, 2),
            'inputs': inputs
        }
        
        # Store in history
        self.prediction_history.append(result)
        
        return result
    
    def display_prediction(self, prediction: Dict):
        """
        Display prediction in a formatted way
        
        Args:
            prediction: Prediction dictionary from predict_reach_X methods
        """
        print("\n" + "="*60)
        print(f" E. COLI PREDICTION - {prediction['reach']}")
        print("="*60)
        
        print(f"\n Predicted E. coli: {prediction['predicted_ecoli_cfu']:.2f} cfu/100mL")
        print(f" Threshold: {prediction['threshold_cfu']} cfu/100mL")
        
        if prediction['is_safe']:
            print(f"\n✅ SAFE - Fly {prediction['flag_color']} FLAG")
            print(f"   Safety margin: {prediction['safety_margin']:.2f} cfu/100mL below threshold")
        else:
            print(f"\n⚠️  UNSAFE - Fly {prediction['flag_color']} FLAG")
            print(f"   Exceeds threshold by: {-prediction['safety_margin']:.2f} cfu/100mL")
        
        print(f"\n Prediction time: {prediction['timestamp']}")
        
        print("\n Input Variables:")
        for key, value in prediction['inputs'].items():
            print(f"   {key}: {value}")
        
        print("="*60 + "\n")
    
    def get_prediction_history(self):
        """Get all prediction history"""
        return self.prediction_history
    
    @staticmethod
    def demo_prediction():
        """Run a demo prediction with sample data"""
        predictor = EcoliPredictor()
        
        print("\n Running Demo Prediction...")
        
        # Example data for Reach 4 (BU area)
        # These would come from weather APIs and sensors in production
        prediction = predictor.predict_reach_4(
            rainfall_12h=0.5,      # 0.5 inches of rain in last 12 hours
            humidity_3d=65.0,       # 65% average humidity
            dew_point=55.0,         # 55°F dew point
            gage_height=2.3,        # 2.3 ft gage height
            streamflow_daily=150.0  # 150 cfs streamflow
        )
        
        predictor.display_prediction(prediction)
        
        return prediction


if __name__ == "__main__":
    # Run demo
    EcoliPredictor.demo_prediction()