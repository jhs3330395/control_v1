import serial
import json
import time
import threading
import sys

# Configuration
SERIAL_PORT = '/dev/ttyUSB0'  # Might need to be 'COM3' on Windows or '/dev/ttyACM0' on Linux
BAUD_RATE = 115200

def read_from_port(ser):
    while True:
        try:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8').strip()
                if line:
                    try:
                        data = json.loads(line)
                        print(f"[RECV] {data}")
                    except json.JSONDecodeError:
                        print(f"[RAW] {line} (Not JSON)")
        except OSError as e:
            print(f"Serial error: {e}")
            break
        except Exception as e:
            print(f"Error reading serial: {e}")
        time.sleep(0.01)

def send_command(ser, command_dict):
    try:
        json_str = json.dumps(command_dict) + '\n'  # Add newline as delimiter
        ser.write(json_str.encode('utf-8'))
        print(f"[SEND] {json_str.strip()}")
    except Exception as e:
        print(f"Failed to send command: {e}")
        
def main():
    try:    
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        print(f"Connected to {SERIAL_PORT} at {BAUD_RATE} baud.")
    except serial.SerialException as e:
        print(f"Could not open serial port {SERIAL_PORT}: {e}")
        print("Check if the device is connected and you have permissions.")
        return

    thread = threading.Thread(target=read_from_port, args=(ser,), daemon=True)
    thread.start()

    try:
        print("Starting command loop. Press Ctrl+C to exit.")
        while True:
            send_command(ser, {"angle1": 0, "angle2": 0})
            time.sleep(2)
            send_command(ser, {"angle1": 180, "angle2": 180})
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\nExiting program.")
    finally:
        ser.close()
        print("Serial port closed.")

if __name__ == "__main__":
    main()
