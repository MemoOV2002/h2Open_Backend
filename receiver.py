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
                'sensor_id',
                'temperature',
                'ph',
                'turbidity',
                'dissolved_oxygen',
                'conductivity',
                'humidity',
                'distance',
                'value2',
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
        print(f"PACKET RECEIVED at {datetime.now().strftime('%H:%M:%S')}")
        print("="*50)
        
        try:
            # Extract basic packet info
            sender = packet.get('fromId', 'Unknown')
            snr = packet.get('rxSnr', 0)
            rssi = packet.get('rxRssi', 0)
            
            print(f"From: {sender}")
            print(f"SNR: {snr} dB")
            print(f"RSSI: {rssi} dBm")
            
            # FILTER: Only process decoded packets
            if 'decoded' not in packet:
                print("\nSkipping: Non-decoded packet (likely system telemetry)")
                print("Waiting for TEXT messages with sensor data...")
                return
            
            decoded = packet['decoded']
            
            # FILTER: Only process TEXT_MESSAGE_APP packets
            portnum = decoded.get('portnum', 'Unknown')
            if portnum != 'TEXT_MESSAGE_APP':
                print(f"\nSkipping: Packet type '{portnum}'")
                print("This is a Meshtastic system message, not sensor data")
                print("Waiting for TEXT_MESSAGE_APP packets...")
                return
            
            # Check for text message
            if 'text' not in decoded:
                print("\nSkipping: No text content in packet")
                return
            
            payload = decoded.get('text', '')
            print(f"\nTEXT MESSAGE RECEIVED:")
            print(f"Content: {payload}")
            
            # Try to parse as sensor data
            sensor_values = self._parse_sensor_data(payload)
            
            if sensor_values:
                self._display_sensor_data(sensor_values)
                self._save_data_point(sender, sensor_values, snr, rssi, payload)
            else:
                print("\nCould not parse as sensor data")
                print("Supported formats:")
                print('  JSON: {"temperature": 20.5, "ph": 7.2, ...}')
                print("  CSV: 20.5,7.2,15.3,8.5,250.0")
                print("  SENS: SENS:0,20.08,26.24,98.44")
            
            print("="*50 + "\n")
            
        except Exception as e:
            print(f"Error processing packet: {e}")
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
        # Try parsing as JSON
        try:
            data = json.loads(payload)
            # Verify it has sensor fields
            if 'temperature' in data or 'ph' in data:
                return data
        except json.JSONDecodeError:
            pass
        
        # Try parsing "SENS:" format (e.g., "SENS:0,21.83,23.93,98.44")
        if payload.startswith('SENS:'):
            try:
                # Remove "SENS:" prefix and split
                parts = payload[5:].split(',')
                if len(parts) >= 2:
                    # Parse all available values
                    result = {
                        'format': 'SENS'
                    }
                    
                    # First value is sensor ID
                    if len(parts) >= 1:
                        try:
                            result['sensor_id'] = int(parts[0])
                        except ValueError:
                            result['sensor_id'] = parts[0]
                    
                    # Second value is temperature
                    if len(parts) >= 2:
                        result['temperature'] = float(parts[1])
                    
                    # Third value is humidity
                    if len(parts) >= 3:
                        result['humidity'] = float(parts[2])
                    
                    # Fourth value is distance
                    if len(parts) >= 4:
                        result['distance'] = float(parts[3])
                    
                    return result
            except (ValueError, IndexError) as e:
                print(f"Error parsing SENS format: {e}")
                pass
        
        # Try parsing as comma-separated values (5 values for water quality)
        try:
            parts = payload.split(',')
            if len(parts) >= 5:
                return {
                    'format': 'CSV',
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
        print("\nSENSOR READINGS:")
        print("-" * 40)
        
        # Display format type if present
        if 'format' in data:
            print(f"  Format: {data['format']}")
        
        # Display all available sensor values
        if 'sensor_id' in data:
            print(f"  Sensor ID: {data['sensor_id']}")
        if 'temperature' in data:
            print(f"  Temperature: {data['temperature']:.2f} C")
        if 'humidity' in data:
            print(f"  Humidity: {data['humidity']:.2f} %")
        if 'distance' in data:
            print(f"  Distance: {data['distance']:.2f} cm")
        if 'ph' in data:
            print(f"  pH: {data['ph']:.2f}")
        if 'turbidity' in data:
            print(f"  Turbidity: {data['turbidity']:.2f} NTU")
        if 'dissolved_oxygen' in data:
            print(f"  Dissolved O2: {data['dissolved_oxygen']:.2f} mg/L")
        if 'conductivity' in data:
            print(f"  Conductivity: {data['conductivity']:.2f} uS/cm")
        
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
                    sensor_values.get('sensor_id', ''),
                    sensor_values.get('temperature', ''),
                    sensor_values.get('ph', ''),
                    sensor_values.get('turbidity', ''),
                    sensor_values.get('dissolved_oxygen', ''),
                    sensor_values.get('conductivity', ''),
                    sensor_values.get('humidity', ''),
                    sensor_values.get('distance', ''),
                    '',  # value2 (empty for now)
                    snr,
                    rssi,
                    raw_payload
                ])
            
            print(f"\nData saved to {self.csv_file}")
    
    def on_connection(self, interface, topic=pub.AUTO_TOPIC):
        """Callback when connection to T-Beam is established"""
        print("\n" + "="*50)
        print("CONNECTED TO T-BEAM RECEIVER!")
        print("="*50)
        print("\nListening for sensor data from buoy...")
        print("\nSupported formats:")
        print('  JSON: {"temperature": 20.5, "ph": 7.2, "turbidity": 15.3, "dissolved_oxygen": 8.5, "conductivity": 250.0}')
        print("  CSV: 20.5,7.2,15.3,8.5,250.0")
        print("  SENS: SENS:0,20.08,26.24,98.44")
        print("\nPress Ctrl+C to stop\n")
    
    def start_listening(self):
        """Start listening for messages from T-Beam"""
        try:
            # Subscribe to Meshtastic events
            pub.subscribe(self.on_receive, "meshtastic.receive")
            pub.subscribe(self.on_connection, "meshtastic.connection.established")
            
            print("Connecting to T-Beam...")
            if self.port:
                print(f"Using port: {self.port}")
            else:
                print("Auto-detecting port...")
            
            # Connect to T-Beam
            self.interface = meshtastic.serial_interface.SerialInterface(
                devPath=self.port
            )
            
            # Keep program running
            print("\nWaiting for data...")
            while True:
                import time
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\nStopping receiver...")
            self.stop()
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()
            self.stop()
    
    def stop(self):
        """Stop the receiver and close connections"""
        if self.interface:
            self.interface.close()
        
        print(f"\nSession Summary:")
        print(f"Total packets received: {len(self.sensor_data)}")
        if self.save_data:
            print(f"Data saved to: {self.csv_file}")
        print("\nGoodbye!\n")
    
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
    
    print("\nAvailable Serial Ports:")
    print("-" * 50)
    
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("No ports found!")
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
        help='Serial port for T-Beam (e.g., /dev/cu.usbserial-58971201781)',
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