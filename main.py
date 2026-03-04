# import time

# from memory_monitor import get_ram_info
# from process_monitor import (
#     get_running_processes,
#     update_memory_history,
#     memory_history
# )
# from leak_detector import detect_memory_leak


# print(" Memory Leak Detection Started...\n")

# while True:

#     # System RAM
#     ram = get_ram_info("MB")
#     print("\n===== SYSTEM RAM =====")
#     print(f"Total     : {ram['total_ram']:.2f} MB")
#     print(f"Used      : {ram['used_ram']:.2f} MB")
#     print(f"Available : {ram['available_ram']:.2f} MB")

#     # Processes
#     processes = get_running_processes()

#     # Update history
#     update_memory_history(processes)

#     print("\nPID\tPROCESS\t\tSTATUS")
#     print("-" * 40)

#     leak_found = False

#     # Leak detection
#     for p in processes:
#         pid = p["pid"]
#         name = p["name"]
#         history = memory_history.get(pid, [])

#         status = detect_memory_leak(history)

#         if status == "POSSIBLE_LEAK":
#             print(f"{pid}\t{name[:15]:15}\t POSSIBLE LEAK")
#             leak_found = True

#     if not leak_found:
#         print("No memory leaks detected.")

#     time.sleep(10)

import time

from memory_monitor import get_ram_info
from process_monitor import (
    get_running_processes,
    update_memory_history,
    memory_history
)
from leak_detector import detect_memory_leak


print("Memory Leak Detection Started...\n")

while True:

    #SYSTEM RAM
    ram = get_ram_info("MB")
    print("\n===== SYSTEM RAM =====")
    print(f"Total     : {ram['total_ram']:.2f} MB")
    print(f"Used      : {ram['used_ram']:.2f} MB")
    print(f"Available : {ram['available_ram']:.2f} MB")

    # PROCESS MONITORING
    processes = get_running_processes()

    # Update memory history
    update_memory_history(processes)

    print("\nPID\tPROCESS\t\tSTATUS")
    print("-" * 40)

    # LEAK DETECTION (SHOW NORMAL + LEAK)
    for p in processes:
        pid = p["pid"]
        name = p["name"]
        history = memory_history.get(pid, [])

        status = detect_memory_leak(history)

        print(f"{pid}\t{name[:15]:15}\t{status}")

    time.sleep(5)
