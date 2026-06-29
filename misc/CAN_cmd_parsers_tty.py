import sys
import socket
import time
import winsound
frequency = 2500  # Set Frequency To 2500 Hertz
duration = 500  # Set Duration To 1000 ms == 1 second
winsound.Beep(frequency, duration)

# --- Configuration ---
# Put the ACTUAL IP address of your gateway box / MCU here!
GATEWAY_IP = "192.168.43.1"  
GATEWAY_PORT = 1024              # The port the gateway box is listening on
BUFFER_SIZE = 4096

def get_ascii_representation(raw_bytes):
    """Converts a byte string to readable ASCII characters, or dots if unprintable."""
    ascii_chars = []
    for b in raw_bytes:
        if 32 <= b <= 126:
            ascii_chars.append(chr(b))
        else:
            ascii_chars.append('.')
    return "".join(ascii_chars)

def process_frame(payload_bytes):
    """Parses individual validated frame contents for telemetry data."""
    hex_string = " ".join(f"{b:02x}" for b in payload_bytes)
    ascii_string = get_ascii_representation(payload_bytes)
    meaning = ""
    
    if len(payload_bytes) >= 1:
        cmd = payload_bytes[0]
        
        if cmd == 0xD0 and len(payload_bytes) >= 4:
            sub = payload_bytes[1]
            mod = payload_bytes[2]
            val = payload_bytes[3]
            
            if sub == ord('C'):  # 0x43
                if mod == ord('U'):   meaning = f" -> [VEHICLE_SPEED]: {val} km/h"
                elif mod == ord('T'): meaning = f" -> [REVERSE_GEAR]: {'ENGAGED' if val == ord('2') else 'DISENGAGED'}"
                elif mod == ord('X'): meaning = f" -> [STEERING_ANGLE_BITS]: {val & 3}"
                elif mod == 0x5c: 
                    rpm = int.from_bytes(payload_bytes[3:5], byteorder='big') if len(payload_bytes) >= 5 else val
                    meaning = f" -> [ENGINE_RPM]: {rpm}"
            elif sub == ord('K') and len(payload_bytes) >= 10:
                key = chr(payload_bytes[9]) if 32 <= payload_bytes[9] <= 126 else f"0x{payload_bytes[9]:02x}"
                meaning = f" -> [KEY_EVENT]: '{key}'"
            elif sub == ord('L'):
                if mod == ord('A'):
                    meaning = " -> [PDC]: " + " ".join(f"{b}" for b in payload_bytes[3:11])
                    if any(b < 0x60 for b in payload_bytes[3:11]):
                        winsound.Beep(frequency, duration)
                    
        elif cmd == 0x8D and len(payload_bytes) >= 7:
            meaning = f" -> [LIGHTS_CONTROL]: {'NIGHT_MODE' if payload_bytes[6] == 1 else 'DAY_MODE'}"
        elif cmd == 0x8B and len(payload_bytes) >= 7:
            meaning = f" -> [BACKUP_CAM_HARDWARE_IO]: {'HIGH' if payload_bytes[6] == 1 else 'LOW'}"
        else:
            meaning = " -> UNKNOWN"

    print(f"[PACKET {hex_string}] ; [{ascii_string}]{meaning}")

def run_socket_client():
    """Connects to the remote CAN gateway as a client and streams raw data."""
    print(f"[*] Core Client deployed. Target gateway: {GATEWAY_IP}:{GATEWAY_PORT}")
    print("-" * 100)
    
    while True:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        try:
            print(f"[*] Attempting connection to {GATEWAY_IP}:{GATEWAY_PORT}...")
            client_socket.connect((GATEWAY_IP, GATEWAY_PORT))
            print("[+] Connected successfully! Streaming live vehicle telemetry...")
            print("-" * 100)
            
            stream_buffer = bytearray()
            
            while True:
                chunk = client_socket.recv(BUFFER_SIZE)
                if not chunk:
                    print("[-] Connection dropped by remote server.")
                    break
                
                stream_buffer.extend(chunk)
                idx = 0
                
                # Walk the streaming analysis window
                while idx < (len(stream_buffer) - 4):
                    if (stream_buffer[idx] == 0xAA and stream_buffer[idx+1] == 0x55) or \
                       (stream_buffer[idx] == 0x55 and stream_buffer[idx+1] == 0xAA):
                        
                        payload_len = int.from_bytes(stream_buffer[idx+2:idx+4], byteorder='big')
                        
                        if payload_len == 0 or payload_len > 128:
                            idx += 1
                            continue
                        
                        total_packet_len = 2 + 2 + payload_len
                        
                        if idx + total_packet_len <= len(stream_buffer):
                            full_packet = stream_buffer[idx : idx + total_packet_len]
                            payload_bytes = full_packet[4:]
                            
                            process_frame(payload_bytes)
                            
                            idx += total_packet_len
                            continue
                        else:
                            # Frame fragmented; wait for the next chunk
                            break
                    idx += 1
                
                if idx > 0:
                    del stream_buffer[:idx]
                    
        except socket.error as e:
            print(f"[-] Connection failed ({e}). Retrying in 3 seconds...")
            time.sleep(3)
        except KeyboardInterrupt:
            print("\n[*] Shutting down client stream processor.")
            client_socket.close()
            break
        finally:
            client_socket.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        GATEWAY_IP = sys.argv[1]
    if len(sys.argv) > 2:
        GATEWAY_PORT = int(sys.argv[2])
        
    run_socket_client()