import time

leak = []

while True:
    leak.append(bytearray(15 * 1024 * 1024))  # 15 MB each cycle
    print("Leaking memory...")
    time.sleep(1)
