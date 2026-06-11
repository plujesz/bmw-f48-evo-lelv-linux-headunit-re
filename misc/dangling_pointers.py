import struct

def find_dangling_pointers(file_path, flash_base, erased_start, erased_end):
    """
    Scans a binary file for little-endian 32-bit pointers that fall 
    within a specific erased/missing memory range.
    """
    print(f"[*] Scanning {file_path}...")
    print(f"[*] Target range to catch: 0x{erased_start:08X} - 0x{erased_end:08X}")
    
    with open(file_path, "rb") as f:
        data = f.read()

    total_bytes = len(data)
    found_count = 0

    # Step through the binary 2 bytes at a time (captures misaligned pointers)
    # Use step=4 if you only care about strictly 4-byte aligned data/vector tables
    for offset in range(0, total_bytes - 3, 2):
        four_bytes = data[offset:offset+4]
        
        # Unpack as a little-endian 32-bit unsigned integer (<I)
        pointer = struct.unpack("<I", four_bytes)[0]
        
        # Check if this pointer falls into your erased block
        if erased_start <= pointer <= erased_end:
            # Calculate where this pointer physically lives inside the flash memory
            flash_address = flash_base + offset
            
            print(f"Found dangling reference!")
            print(f"  -> At file offset: 0x{offset:06X} (Flash Addr: 0x{flash_address:08X})")
            print(f"  -> Points to void: 0x{pointer:08X}")
            print("-" * 40)
            found_count += 1

    print(f"[+] Scan complete. Found {found_count} potential dangling pointers.")

# --- CONFIGURATION ---
# Based on your previous file, we assume standard STM32 / ARM flash space
FILE_PATH = "backup.bin"
FLASH_BASE_ADDR = 0x08000000  # Physical start of internal flash memory

# Define the boundaries of where you suspect the erased part used to be
# (Change these values to match your specific target's layout)
ERASED_REGION_START = 0x08001240 
ERASED_REGION_END   = 0x08008000

if __name__ == "__main__":
    find_dangling_pointers(FILE_PATH, FLASH_BASE_ADDR, ERASED_REGION_START, ERASED_REGION_END)
