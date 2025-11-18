"""
Realistic Decision Algorithm
Uses E. coli prediction with static environmental data + real-time temp/humidity
"""

from ecoli_predictor import EcoliPredictor
from datetime import datetime


class RealisticWaterSafetyDecision:
    """Makes water safety decisions using E. coli model + available sensors"""
    
    def __init__(self):
        self.ecoli_predictor = EcoliPredictor()
        
        # Static environmental parameters (set these based on seasonal averages)
        # These would be updated periodically, not real-time
        self.default_environmental = {
            'rainfall_12h': 0.1,        # Typical light rain
            'dew_point': 55.0,          # Typical for Boston area
            'gage_height': 2.0,         # Normal water level
            'streamflow_daily': 120.0,  # Average flow rate
            'days_since_rain': 2.0      # Assumed average
        }
        
        # Safety thresholds for direct sensor checks
        self.temp_min_safe = 10.0
        self.temp_max_safe = 30.0
    
    def make_decision(self, sensor_data, environmental_override=None):
        """
        Make comprehensive water safety decision
        
        Args:
            sensor_data: Dict with temperature, humidity, distance (real-time)
            environmental_override: Optional dict to override default environmental data
            
        Returns:
            Dictionary with decision and E. coli prediction
        """
        print("\n" + "="*60)
        print("WATER SAFETY DECISION - COMPREHENSIVE")
        print("="*60)
        
        decision = {
            'timestamp': datetime.now().isoformat(),
            'is_safe': True,
            'flag_color': 'BLUE',
            'confidence': 100,
            'reasons': [],
            'warnings': [],
            'sensor_data': sensor_data,
            'ecoli_prediction': None
        }
        
        # Extract real-time sensor data
        temperature = sensor_data.get('temperature')
        humidity = sensor_data.get('humidity')
        distance = sensor_data.get('distance')  # For logging only
        
        print("\nReal-Time Sensor Data:")
        print("-" * 40)
        if temperature is not None:
            print(f"Temperature: {temperature:.2f} °C")
        if humidity is not None:
            print(f"Humidity: {humidity:.2f} %")
        if distance is not None:
            print(f"Distance: {distance:.2f} cm (logged, not used in decision)")
        
        # Prepare environmental data for E. coli prediction
        env_data = self.default_environmental.copy()
        if environmental_override:
            env_data.update(environmental_override)
        
        # Use real-time humidity for 3-day average (best we can do)
        if humidity is not None:
            env_data['humidity_3d'] = humidity
        else:
            env_data['humidity_3d'] = 65.0  # Default
        
        print("\nEnvironmental Parameters for E. coli Model:")
        print("-" * 40)
        print(f"Rainfall (12h): {env_data['rainfall_12h']:.2f} inches")
        print(f"Humidity (3d avg): {env_data['humidity_3d']:.2f} %")
        print(f"Dew Point: {env_data['dew_point']:.2f} °F")
        print(f"Gage Height: {env_data['gage_height']:.2f} ft")
        print(f"Streamflow: {env_data['streamflow_daily']:.2f} cfs")
        
        # Step 1: E. coli Prediction
        print("\n" + "="*60)
        print("STEP 1: E. COLI PREDICTION (CRWA Reach 4 Model)")
        print("="*60)
        
        ecoli_prediction = self.ecoli_predictor.predict_reach_4(
            rainfall_12h=env_data['rainfall_12h'],
            humidity_3d=env_data['humidity_3d'],
            dew_point=env_data['dew_point'],
            gage_height=env_data['gage_height'],
            streamflow_daily=env_data['streamflow_daily']
        )
        
        decision['ecoli_prediction'] = ecoli_prediction
        
        print(f"\nPredicted E. coli: {ecoli_prediction['predicted_ecoli_cfu']:.2f} cfu/100mL")
        print(f"Threshold: {ecoli_prediction['threshold_cfu']} cfu/100mL")
        print(f"Result: {ecoli_prediction['flag_color']} FLAG")
        
        if not ecoli_prediction['is_safe']:
            decision['is_safe'] = False
            decision['flag_color'] = 'RED'
            decision['reasons'].append(
                f"E. coli prediction exceeds safe threshold: {ecoli_prediction['predicted_ecoli_cfu']:.2f} > {ecoli_prediction['threshold_cfu']} cfu/100mL"
            )
            decision['confidence'] -= 50
        else:
            safety_margin = ecoli_prediction['safety_margin']
            print(f"Safety margin: {safety_margin:.2f} cfu/100mL below threshold")
        
        # Step 2: Temperature Check
        print("\n" + "="*60)
        print("STEP 2: TEMPERATURE SAFETY CHECK")
        print("="*60)
        
        if temperature is not None:
            if temperature < self.temp_min_safe:
                decision['is_safe'] = False
                decision['flag_color'] = 'RED'
                decision['reasons'].append(
                    f"Water too cold: {temperature:.2f}°C < {self.temp_min_safe}°C (hypothermia risk)"
                )
                decision['confidence'] -= 40
                print(f"✗ UNSAFE: Water too cold ({temperature:.2f}°C)")
            elif temperature > self.temp_max_safe:
                decision['warnings'].append(
                    f"Water very warm: {temperature:.2f}°C (increased bacteria risk)"
                )
                decision['confidence'] -= 15
                print(f"⚠ WARNING: Water is very warm ({temperature:.2f}°C)")
            elif temperature < 15:
                decision['warnings'].append("Water is cold - use caution")
                decision['confidence'] -= 5
                print(f"⚠ CAUTION: Water is cold ({temperature:.2f}°C)")
            else:
                print(f"✓ Temperature is safe: {temperature:.2f}°C")
        
        # Step 3: Humidity Analysis (contextual)
        print("\n" + "="*60)
        print("STEP 3: HUMIDITY ANALYSIS")
        print("="*60)
        
        if humidity is not None:
            if humidity > 85:
                decision['warnings'].append(
                    f"Very high humidity ({humidity:.2f}%) - potential for bacterial growth"
                )
                decision['confidence'] -= 5
                print(f"⚠ High humidity: {humidity:.2f}%")
            else:
                print(f"✓ Humidity acceptable: {humidity:.2f}%")
        
        # Final confidence bounds
        decision['confidence'] = max(0, min(100, decision['confidence']))
        
        # Display final decision
        self._display_decision(decision)
        
        return decision
    
    def _display_decision(self, decision):
        """Display the comprehensive decision"""
        print("\n" + "="*60)
        print("FINAL DECISION")
        print("="*60)
        
        status = "SAFE" if decision['is_safe'] else "UNSAFE"
        print(f"\n{'✓' if decision['is_safe'] else '✗'} Water Status: {status}")
        print(f"🚩 Flag Color: {decision['flag_color']}")
        print(f"📊 Confidence: {decision['confidence']}%")
        
        # E. coli summary
        if decision['ecoli_prediction']:
            ecoli = decision['ecoli_prediction']
            print(f"\n🦠 E. coli Assessment:")
            print(f"   Predicted: {ecoli['predicted_ecoli_cfu']:.2f} cfu/100mL")
            print(f"   Status: {'SAFE' if ecoli['is_safe'] else 'UNSAFE'}")
        
        if decision['reasons']:
            print("\n❌ Unsafe Reasons:")
            for i, reason in enumerate(decision['reasons'], 1):
                print(f"   {i}. {reason}")
        
        if decision['warnings']:
            print("\n⚠️  Warnings:")
            for i, warning in enumerate(decision['warnings'], 1):
                print(f"   {i}. {warning}")
        
        print("\n📋 Recommendation:")
        if decision['is_safe']:
            if decision['confidence'] >= 85:
                print("   ✓ Water is SAFE for recreational boating")
                print("   ✓ Minimal health risks detected")
            elif decision['confidence'] >= 70:
                print("   ✓ Water appears safe but exercise caution")
                print("   ⚠ Monitor conditions")
            else:
                print("   ⚠ Marginal conditions - use discretion")
        else:
            print("   ✗ DO NOT ENTER WATER")
            print("   ✗ Potential health hazards present")
            print("   ✗ Wait for conditions to improve")
        
        print("\n" + "="*60)
        print("Data Sources:")
        print("  • Real-time: Temperature, Humidity")
        print("  • Static: Rainfall, Streamflow, Gage Height, Dew Point")
        print("  • Model: CRWA 2025 E. coli Prediction (Reach 4)")
        print("="*60)


def demo_realistic_decision():
    """Demo with realistic scenarios"""
    
    decision_maker = RealisticWaterSafetyDecision()
    
    print("\n" + "🌊" * 30)
    print("REALISTIC WATER SAFETY DECISION DEMO")
    print("Real-time: Temperature & Humidity")
    print("E. coli Model: With Static Environmental Data")
    print("🌊" * 30)
    
    # Scenario 1: Good conditions (from your actual SENS data)
    print("\n\nSCENARIO 1: Normal Day (Your Actual Data)")
    print("="*60)
    
    sensor_data_1 = {
        'sensor_id': 0,
        'temperature': 20.08,   # From SENS:0,20.08,26.24
        'humidity': 26.24,      # From SENS:0,20.08,26.24
        'distance': 75.0
    }
    
    decision_1 = decision_maker.make_decision(sensor_data_1)
    
    # Scenario 2: Cold water
    print("\n\nSCENARIO 2: Cold Water Day")
    print("="*60)
    
    sensor_data_2 = {
        'sensor_id': 0,
        'temperature': 8.0,     # Too cold
        'humidity': 65.0,
        'distance': 80.0
    }
    
    decision_2 = decision_maker.make_decision(sensor_data_2)
    
    # Scenario 3: After rain (override environmental data)
    print("\n\nSCENARIO 3: After Heavy Rain (Simulated)")
    print("="*60)
    
    sensor_data_3 = {
        'sensor_id': 0,
        'temperature': 18.5,
        'humidity': 88.0,       # High humidity after rain
        'distance': 45.0        # Lower distance = higher water
    }
    
    # Override with post-rain conditions
    environmental_override = {
        'rainfall_12h': 2.0,    # Heavy rain
        'gage_height': 3.5,     # Higher water level
        'streamflow_daily': 350.0  # High flow
    }
    
    decision_3 = decision_maker.make_decision(sensor_data_3, environmental_override)
    
    # Scenario 4: Warm summer day
    print("\n\nSCENARIO 4: Hot Summer Day")
    print("="*60)
    
    sensor_data_4 = {
        'sensor_id': 0,
        'temperature': 28.0,    # Warm
        'humidity': 75.0,       # High humidity
        'distance': 70.0
    }
    
    decision_4 = decision_maker.make_decision(sensor_data_4)
    
    print("\n" + "="*60)
    print("DEMO COMPLETE")
    print("="*60)
    print("\nKey Features:")
    print("  ✓ Real-time temperature and humidity")
    print("  ✓ E. coli prediction using CRWA model")
    print("  ✓ Static environmental parameters (can be updated)")
    print("  ✓ Distance logged but not used in decision")
    print("  ✓ Comprehensive safety assessment")
    print("\nFor Production:")
    print("  • Update static parameters seasonally")
    print("  • Add weather API integration (future)")
    print("  • Add river gauge API (future)")


if __name__ == "__main__":
    demo_realistic_decision()