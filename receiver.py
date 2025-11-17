"""
Water Quality Sensor Data Receiver
Receives sensor data from T-Beam via LoRa/Meshtastic
"""

import meshtastic
import meshtastic.serial_interface
from pubsub import pub
import json
import csv
from datetime import datetime
from pathlib import Path
import sys
import argparse


class SensorDataReceiver:
    """Receives and processes sensor data from water quality monitoring buoy"""
    
    def __init__(self, port=None, save_data=True):
        """
        Initialize the receiver
        
        Args:
            port: Serial port for T-Beam (None for auto-detect)
            save_data: Whether to save received data to CSV
        """
        self.port = port
        self.save_data = save_data
        self.sensor_data = []
        self.interface = None
        
        # Create data directory if saving
        if save_data:
            self.data_dir = Path("data/sensor_logs")
            self.data_dir.mkdir(parents=True, exist_ok=True)
            
            # Create CSV file with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.csv_file = self.data_dir / f"sensor_data_{timestamp}.csv"
            self._init_csv()
    
    def _init_csv(self):
        """Initialize CSV file with headers"""
        with open(self.csv_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'timestamp',
                'sender_id',
                'temperature',
                'ph',
                'turbidity',
                'dissolved_oxygen',
                'conductivity',
                'snr',
                'rssi',
                'raw_payload'
            ])
    
    def on_receive(self, packet, interface):
        """
        Callback when a packet is received from T-Beam
        
        Args:
            packet: The received packet
            interface: The interface that received it
        """
        print("\n" + "="*50)
        print(f" PACKET RECEIVED at {datetime.now().strftime('%H:%M:%S')}")
        print("="*50)
        
        try:
            # Print raw packet for debugging
            print(f"Raw packet: {packet}")
            
            # Extract basic packet info
            sender = packet.get('fromId', 'Unknown')
            snr = packet.get('rxSnr', 0)
            rssi = packet.get('rxRssi', 0)
            
            print(f"From: {sender}")
            print(f"SNR: {snr} dB")
            print(f"RSSI: {rssi} dBm")
            
            # Check if packet has decoded data
            if 'decoded' in packet:
                decoded = packet['decoded']
                
                # Check for text message
                if decoded.get('portnum') == 'TEXT_MESSAGE_APP':
                    payload = decoded.get('text', '')
                    print(f"\n Text Message: {payload}")
                    
                    # Try to parse as JSON sensor data
                    sensor_values = self._parse_sensor_data(payload)
                    
                    if sensor_values:
                        self._display_sensor_data(sensor_values)
                        self._save_data_point(sender, sensor_values, snr, rssi, payload)
                
                # Check for binary data
                elif 'payload' in decoded:
                    payload = decoded['payload']
                    print(f"\n Binary payload: {payload}")
                    
                    # You may need to decode binary format based on Frederick's implementation
                    # For now, store as-is
                    self._save_data_point(sender, {}, snr, rssi, str(payload))
            
            print("="*50 + "\n")
            
        except Exception as e:
            print(f"❌ Error processing packet: {e}")
            import traceback
            traceback.print_exc()
    
    def _parse_sensor_data(self, payload):
        """
        Parse sensor data from payload
        
        Args:
            payload: String payload from T-Beam
            
        Returns:
            Dictionary of sensor values or None if parsing fails
        """
        try:
            # Try parsing as JSON
            data = json.loads(payload)
            return data
        except json.JSONDecodeError:
            # Try parsing as comma-separated values
            try:
                parts = payload.split(',')
                if len(parts) >= 5:
                    return {
                        'temperature': float(parts[0]),
                        'ph': float(parts[1]),
                        'turbidity': float(parts[2]),
                        'dissolved_oxygen': float(parts[3]),
                        'conductivity': float(parts[4])
                    }
            except (ValueError, IndexError):
                pass
        
        return None
    
    def _display_sensor_data(self, data):
        """Display sensor data in a formatted way"""
        print("\n🌊 SENSOR READINGS:")
        print("-" * 40)
        
        if 'temperature' in data:
            print(f"    Temperature: {data['temperature']:.2f} °C")
        if 'ph' in data:
            print(f"    pH: {data['ph']:.2f}")
        if 'turbidity' in data:
            print(f"   Turbidity: {data['turbidity']:.2f} NTU")
        if 'dissolved_oxygen' in data:
            print(f"   Dissolved O₂: {data['dissolved_oxygen']:.2f} mg/L")
        if 'conductivity' in data:
            print(f"   Conductivity: {data['conductivity']:.2f} µS/cm")
        
        print("-" * 40)
    
    def _save_data_point(self, sender, sensor_values, snr, rssi, raw_payload):
        """Save data point to memory and CSV file"""
        data_point = {
            'timestamp': datetime.now().isoformat(),
            'sender': sender,
            'sensor_values': sensor_values,
            'snr': snr,
            'rssi': rssi,
            'raw_payload': raw_payload
        }
        
        self.sensor_data.append(data_point)
        
        if self.save_data:
            with open(self.csv_file, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    data_point['timestamp'],
                    sender,
                    sensor_values.get('temperature', ''),
                    sensor_values.get('ph', ''),
                    sensor_values.get('turbidity', ''),
                    sensor_values.get('dissolved_oxygen', ''),
                    sensor_values.get('conductivity', ''),
                    snr,
                    rssi,
                    raw_payload
                ])
            
            print(f"✅ Data saved to {self.csv_file}")
    
    def on_connection(self, interface, topic=pub.AUTO_TOPIC):
        """Callback when connection to T-Beam is established"""
        print("\n" + "🎉" * 25)
        print("✅ CONNECTED TO T-BEAM RECEIVER!")
        print("🎉" * 25 + "\n")
        print("Listening for sensor data from buoy...")
        print("Press Ctrl+C to stop\n")
    
    def start_listening(self):
        """Start listening for messages from T-Beam"""
        try:
            # Subscribe to Meshtastic events
            pub.subscribe(self.on_receive, "meshtastic.receive")
            pub.subscribe(self.on_connection, "meshtastic.connection.established")
            
            print("🔍 Connecting to T-Beam...")
            if self.port:
                print(f"   Using port: {self.port}")
            else:
                print("   Auto-detecting port...")
            
            # Connect to T-Beam
            self.interface = meshtastic.serial_interface.SerialInterface(
                devPath=self.port
            )
            
            # Keep program running
            print("\n⏳ Waiting for data...")
            while True:
                import time
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Stopping receiver...")
            self.stop()
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            self.stop()
    
    def stop(self):
        """Stop the receiver and close connections"""
        if self.interface:
            self.interface.close()
        
        print(f"\n Session Summary:")
        print(f"   Total packets received: {len(self.sensor_data)}")
        if self.save_data:
            print(f"   Data saved to: {self.csv_file}")
        print("\nGoodbye! 👋\n")
    
    def get_latest_data(self):
        """Get the most recent sensor data"""
        if self.sensor_data:
            return self.sensor_data[-1]
        return None
    
    def get_all_data(self):
        """Get all collected sensor data"""
        return self.sensor_data


def list_ports():
    """List all available serial ports"""
    import serial.tools.list_ports
    
    print("\n Available Serial Ports:")
    print("-" * 50)
    
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("   No ports found!")
        return
    
    for i, port in enumerate(ports, 1):
        print(f"   {i}. {port.device}")
        print(f"      Description: {port.description}")
        print(f"      Manufacturer: {port.manufacturer}")
        print()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Water Quality Sensor Data Receiver"
    )
    parser.add_argument(
        '--port',
        help='Serial port for T-Beam (e.g., COM3, /dev/ttyUSB0)',
        default=None
    )
    parser.add_argument(
        '--list-ports',
        action='store_true',
        help='List available serial ports and exit'
    )
    parser.add_argument(
        '--no-save',
        action='store_true',
        help='Do not save data to CSV file'
    )
    
    args = parser.parse_args()
    
    # List ports if requested
    if args.list_ports:
        list_ports()
        return
    
    # Create and start receiver
    receiver = SensorDataReceiver(
        port=args.port,
        save_data=not args.no_save
    )
    
    receiver.start_listening()


if __name__ == "__main__":
    main()