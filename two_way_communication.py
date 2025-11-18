"""
Two-Way Communication with E. coli Prediction
Real-time temp/humidity + E. coli model with static environmental data
"""

import meshtastic.serial_interface
from pubsub import pub
from decision_algorithm_realistic import RealisticWaterSafetyDecision
from datetime import datetime
import time


class RealisticTwoWayCommunication:
    """Two-way communication with comprehensive safety assessment"""
    
    def __init__(self, port=None):
        self.port = port
        self.interface = None
        self.decision_maker = RealisticWaterSafetyDecision()
        self.auto_respond = True
        self.data_log = []
    
    def on_receive(self, packet, interface):
        """Callback when sensor data is received"""
        
        # Filter for TEXT messages
        if 'decoded' not in packet:
            return
        
        decoded = packet['decoded']
        if decoded.get('portnum') != 'TEXT_MESSAGE_APP':
            return
        
        if 'text' not in decoded:
            return
        
        payload = decoded.get('text', '')
        sender = packet.get('fromId', 'Unknown')
        snr = packet.get('rxSnr', 0)
        rssi = packet.get('rxRssi', 0)
        
        print("\n" + "="*60)
        print(f"DATA RECEIVED at {datetime.now().strftime('%H:%M:%S')}")
        print(f"From: {sender}")
        print(f"Signal: SNR={snr} dB, RSSI={rssi} dBm")
        print(f"Content: {payload}")
        print("="*60)
        
        # Parse sensor data
        sensor_data = self._parse_sens_data(payload)
        
        if sensor_data:
            # Log the data
            sensor_data['timestamp'] = datetime.now()
            sensor_data['sender'] = sender
            sensor_data['snr'] = snr
            sensor_data['rssi'] = rssi
            self.data_log.append(sensor_data)
            
            if self.auto_respond:
                # Make safety decision
                print("\n🔍 Analyzing water safety...")
                decision = self.decision_maker.make_decision(sensor_data)
                
                # Send response
                time.sleep(2)
                self.send_safety_status(decision)
        else:
            print("⚠ Could not parse sensor data")
    
    def _parse_sens_data(self, payload):
        """Parse SENS format: SENS:0,20.08,26.24,75.0"""
        if not payload.startswith('SENS:'):
            return None
        
        try:
            parts = payload[5:].split(',')
            result = {
                'sensor_id': int(parts[0]) if len(parts) > 0 else 0,
                'temperature': float(parts[1]) if len(parts) > 1 else None,
                'humidity': float(parts[2]) if len(parts) > 2 else None,
                'distance': float(parts[3]) if len(parts) > 3 else None
            }
            return result
        except Exception as e:
            print(f"Parse error: {e}")
            return None
    
    def send_safety_status(self, decision):
        """Send comprehensive safety status back to buoy"""
        
        status = "SAFE" if decision['is_safe'] else "UNSAFE"
        flag = decision['flag_color']
        confidence = decision['confidence']
        
        # Include E. coli prediction in message
        ecoli_level = "UNKNOWN"
        if decision.get('ecoli_prediction'):
            ecoli = decision['ecoli_prediction']['predicted_ecoli_cfu']
            ecoli_level = f"{ecoli:.0f}"
        
        # Create comprehensive message
        message = f"STATUS:{status}:FLAG_{flag}:CONF_{confidence}:ECOLI_{ecoli_level}"
        
        print("\n" + "="*60)
        print("📡 SENDING SAFETY STATUS TO BUOY")
        print("="*60)
        print(f"Status: {status}")
        print(f"Flag: {flag}")
        print(f"Confidence: {confidence}%")
        print(f"E. coli: {ecoli_level} cfu/100mL")
        print(f"\nMessage: {message}")
        
        try:
            self.interface.sendText(message)
            print("✓ Status sent successfully!")
            print("="*60)
            return True
        except Exception as e:
            print(f"✗ Send error: {e}")
            return False
    
    def get_data_summary(self):
        """Get summary of logged data"""
        if not self.data_log:
            print("No data logged yet")
            return
        
        print("\n" + "="*60)
        print("DATA LOG SUMMARY")
        print("="*60)
        print(f"Total records: {len(self.data_log)}")
        
        if self.data_log:
            temps = [d['temperature'] for d in self.data_log if d['temperature'] is not None]
            humids = [d['humidity'] for d in self.data_log if d['humidity'] is not None]
            
            if temps:
                print(f"\nTemperature:")
                print(f"  Average: {sum(temps)/len(temps):.2f} °C")
                print(f"  Min: {min(temps):.2f} °C")
                print(f"  Max: {max(temps):.2f} °C")
            
            if humids:
                print(f"\nHumidity:")
                print(f"  Average: {sum(humids)/len(humids):.2f} %")
                print(f"  Min: {min(humids):.2f} %")
                print(f"  Max: {max(humids):.2f} %")
    
    def start(self):
        """Start the two-way communication system"""
        print("\n" + "="*60)
        print("REALISTIC TWO-WAY COMMUNICATION SYSTEM")
        print("="*60)
        print("\nFeatures:")
        print("  • Receives real-time temperature & humidity")
        print("  • Logs distance (water level indicator)")
        print("  • E. coli prediction with CRWA model")
        print("  • Comprehensive safety decision")
        print("  • Automatic status response to buoy")
        
        pub.subscribe(self.on_receive, "meshtastic.receive")
        
        print(f"\n🔌 Connecting to T-Beam...")
        self.interface = meshtastic.serial_interface.SerialInterface(devPath=self.port)
        
        print("\n✓ Connected!")
        print("\n⏳ Listening for sensor data...")
        print("Expected format: SENS:0,20.08,26.24,75.0")
        print("  [sensor_id, temp, humidity, distance]")
        print("\nWill automatically:")
        print("  1. Receive sensor data")
        print("  2. Predict E. coli levels")
        print("  3. Make safety decision")
        print("  4. Send status back to buoy")
        print("\nPress Ctrl+C to stop\n")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n🛑 Stopping...")
            self.get_data_summary()
            if self.interface:
                self.interface.close()
            print("\nGoodbye!")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Realistic Two-Way Communication with E. coli Prediction"
    )
    parser.add_argument('--port', help='Serial port for T-Beam')
    parser.add_argument('--no-auto', action='store_true',
                       help='Disable automatic responses')
    
    args = parser.parse_args()
    
    system = RealisticTwoWayCommunication(port=args.port)
    if args.no_auto:
        system.auto_respond = False
        print("⚠ Automatic responses disabled")
    
    system.start()


if __name__ == "__main__":
    main()