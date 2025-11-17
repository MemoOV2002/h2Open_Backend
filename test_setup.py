"""
Test script to verify your setup is working correctly
Run this after installing dependencies
"""

import sys


def test_imports():
    """Test that all required packages are installed"""
    print("🧪 Testing package imports...")
    print("-" * 50)
    
    tests_passed = 0
    tests_failed = 0
    
    # Test meshtastic
    try:
        import meshtastic
        print("✅ meshtastic")
        tests_passed += 1
    except ImportError as e:
        print(f"❌ meshtastic - {e}")
        tests_failed += 1
    
    # Test pubsub
    try:
        from pubsub import pub
        print("✅ pypubsub")
        tests_passed += 1
    except ImportError as e:
        print(f"❌ pypubsub - {e}")
        tests_failed += 1
    
    # Test serial
    try:
        import serial
        print("✅ pyserial")
        tests_passed += 1
    except ImportError as e:
        print(f"❌ pyserial - {e}")
        tests_failed += 1
    
    # Test numpy
    try:
        import numpy
        print("✅ numpy")
        tests_passed += 1
    except ImportError as e:
        print(f"❌ numpy - {e}")
        tests_failed += 1
    
    # Test pandas
    try:
        import pandas
        print("✅ pandas")
        tests_passed += 1
    except ImportError as e:
        print(f"❌ pandas - {e}")
        tests_failed += 1
    
    print("-" * 50)
    print(f"\n📊 Results: {tests_passed} passed, {tests_failed} failed")
    
    return tests_failed == 0


def test_project_files():
    """Test that all project files are present"""
    print("\n📁 Testing project files...")
    print("-" * 50)
    
    from pathlib import Path
    
    files_to_check = [
        'receiver.py',
        'ecoli_predictor.py',
        'config.py',
        'demo.py',
        'requirements.txt',
        'README.md'
    ]
    
    all_present = True
    
    for filename in files_to_check:
        if Path(filename).exists():
            print(f"✅ {filename}")
        else:
            print(f"❌ {filename} - NOT FOUND")
            all_present = False
    
    print("-" * 50)
    return all_present


def test_serial_ports():
    """Test serial port detection"""
    print("\n🔌 Testing serial port detection...")
    print("-" * 50)
    
    try:
        import serial.tools.list_ports
        
        ports = serial.tools.list_ports.comports()
        
        if not ports:
            print("⚠️  No serial ports found")
            print("   (This is OK if T-Beam is not connected)")
            return True
        
        print(f"Found {len(ports)} serial port(s):")
        for port in ports:
            print(f"\n  📍 {port.device}")
            print(f"     Description: {port.description}")
            if port.manufacturer:
                print(f"     Manufacturer: {port.manufacturer}")
        
        print("-" * 50)
        return True
        
    except Exception as e:
        print(f"❌ Error detecting ports: {e}")
        return False


def test_ecoli_predictor():
    """Test E. coli predictor"""
    print("\n🧪 Testing E. coli predictor...")
    print("-" * 50)
    
    try:
        from ecoli_predictor import EcoliPredictor
        
        predictor = EcoliPredictor()
        
        # Run a test prediction
        prediction = predictor.predict_reach_4(
            rainfall_12h=0.5,
            humidity_3d=65.0,
            dew_point=55.0,
            gage_height=2.3,
            streamflow_daily=150.0
        )
        
        # Check that we got expected fields
        required_fields = ['reach', 'predicted_ecoli_cfu', 'is_safe', 'flag_color']
        all_present = all(field in prediction for field in required_fields)
        
        if all_present:
            print("✅ E. coli predictor working correctly")
            print(f"   Test prediction: {prediction['predicted_ecoli_cfu']:.2f} cfu/100mL")
            print(f"   Flag color: {prediction['flag_color']}")
            return True
        else:
            print("❌ E. coli predictor returned unexpected format")
            return False
            
    except Exception as e:
        print(f"❌ Error testing E. coli predictor: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_data_directory():
    """Test that data directory can be created"""
    print("\n📂 Testing data directory...")
    print("-" * 50)
    
    try:
        from pathlib import Path
        
        data_dir = Path("data/sensor_logs")
        data_dir.mkdir(parents=True, exist_ok=True)
        
        if data_dir.exists():
            print(f"✅ Data directory created: {data_dir}")
            return True
        else:
            print("❌ Could not create data directory")
            return False
            
    except Exception as e:
        print(f"❌ Error creating data directory: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*50)
    print("  WATER QUALITY SYSTEM - SETUP TEST")
    print("="*50 + "\n")
    
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}\n")
    
    results = []
    
    # Run all tests
    results.append(("Package imports", test_imports()))
    results.append(("Project files", test_project_files()))
    results.append(("Serial ports", test_serial_ports()))
    results.append(("E. coli predictor", test_ecoli_predictor()))
    results.append(("Data directory", test_data_directory()))
    
    # Summary
    print("\n" + "="*50)
    print("  TEST SUMMARY")
    print("="*50)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
        if not passed:
            all_passed = False
    
    print("="*50)
    
    if all_passed:
        print("\n🎉 All tests passed! Your setup is ready.")
        print("\nNext steps:")
        print("  1. Run demo: python demo.py")
        print("  2. Or connect T-Beam and run: python receiver.py")
    else:
        print("\n⚠️  Some tests failed. Please check:")
        print("  1. Virtual environment is activated")
        print("  2. Dependencies installed: pip install -r requirements.txt")
        print("  3. All project files are present")
    
    print()


if __name__ == "__main__":
    main()