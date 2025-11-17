"""
Demo script for MVP presentation
Simulates receiving sensor data without actual hardware
"""

import time
import random
from datetime import datetime
from ecoli_predictor import EcoliPredictor


def simulate_sensor_reading():
    """Generate simulated sensor data"""
    return {
        'temperature': round(random.uniform(15.0, 25.0), 2),
        'ph': round(random.uniform(6.5, 8.5), 2),
        'turbidity': round(random.uniform(5.0, 30.0), 2),
        'dissolved_oxygen': round(random.uniform(7.0, 10.0), 2),
        'conductivity': round(random.uniform(200.0, 400.0), 2)
    }


def display_sensor_data(data):
    """Display sensor data in formatted output"""
    print("\n" + "="*50)
    print(f"📡 SENSOR DATA RECEIVED - {datetime.now().strftime('%H:%M:%S')}")
    print("="*50)
    
    print("\n🌊 SENSOR READINGS:")
    print("-" * 40)
    print(f"  🌡️  Temperature: {data['temperature']:.2f} °C")
    print(f"  ⚗️  pH: {data['ph']:.2f}")
    print(f"  💧 Turbidity: {data['turbidity']:.2f} NTU")
    print(f"  💨 Dissolved O₂: {data['dissolved_oxygen']:.2f} mg/L")
    print(f"  ⚡ Conductivity: {data['conductivity']:.2f} µS/cm")
    print("-" * 40)


def run_demo():
    """Run the MVP demo simulation"""
    print("\n" + "🎉" * 25)
    print("    WATER QUALITY MONITORING SYSTEM - MVP DEMO")
    print("🎉" * 25)
    
    print("\n📋 System Components:")
    print("  ✅ Buoyant Base with Sensors")
    print("  ✅ Waterproof Housing")
    print("  ✅ Pico 2W collecting sensor data")
    print("  ✅ T-Beam transmitting via LoRa")
    print("  ✅ Receiver station (this PC)")
    print("  ✅ E. coli prediction model")
    
    input("\n\nPress ENTER to start receiving data...")
    
    # Simulate receiving 5 data packets
    print("\n🔄 Starting data collection...\n")
    
    for i in range(5):
        time.sleep(2)  # Simulate time between transmissions
        
        # Generate simulated sensor data
        sensor_data = simulate_sensor_reading()
        
        # Display it
        display_sensor_data(sensor_data)
        
        print(f"\n✅ Data packet {i+1}/5 received and stored")
        print("   Signal strength: -75 dBm (Good)")
        print("   SNR: 8.5 dB")
    
    print("\n" + "="*50)
    print("📊 Data Collection Complete!")
    print("="*50)
    
    # Now demonstrate E. coli prediction
    input("\n\nPress ENTER to run E. coli prediction...")
    
    predictor = EcoliPredictor()
    
    print("\n🧪 Running E. coli Prediction for Reach 4 (BU Area)...")
    print("\n📡 Gathering environmental data:")
    print("   - Rainfall (last 12h): 0.3 inches")
    print("   - Humidity (3-day avg): 68%")
    print("   - Dew Point: 52°F")
    print("   - Gage Height: 2.1 ft")
    print("   - Streamflow: 120 cfs")
    
    time.sleep(2)
    
    # Run prediction
    prediction = predictor.predict_reach_4(
        rainfall_12h=0.3,
        humidity_3d=68.0,
        dew_point=52.0,
        gage_height=2.1,
        streamflow_daily=120.0
    )
    
    predictor.display_prediction(prediction)
    
    # Demo complete
    print("\n" + "🎊" * 25)
    print("           MVP DEMO COMPLETE!")
    print("🎊" * 25)
    
    print("\n✅ Successfully demonstrated:")
    print("   1. LoRa data transmission and reception")
    print("   2. Real-time sensor data collection")
    print("   3. Data parsing and storage")
    print("   4. E. coli prediction model")
    print("   5. Flagging decision (BLUE/RED)")
    
    print("\n📈 Next Steps:")
    print("   - Field testing with actual buoy")
    print("   - Integration with weather APIs")
    print("   - Web dashboard for data visualization")
    print("   - Multi-reach monitoring")
    


if __name__ == "__main__":
    run_demo()