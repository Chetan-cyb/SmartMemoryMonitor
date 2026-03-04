import psutil
from collections import defaultdict

# Store last 10 memory values per process
memory_history = defaultdict(list)
MAX_HISTORY = 10


def get_running_processes():
    processes = []

    for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
        try:
            processes.append({
                "pid": proc.info['pid'],
                "name": proc.info['name'],
                "memory": proc.info['memory_info'].rss  # bytes
            })
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            continue

    return processes


def update_memory_history(processes):
    for p in processes:
        pid = p["pid"]
        mem = p["memory"]

        memory_history[pid].append(mem)

        if len(memory_history[pid]) > MAX_HISTORY:
            memory_history[pid].pop(0)
