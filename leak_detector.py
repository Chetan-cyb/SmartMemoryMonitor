def detect_memory_leak(mem_list, threshold_mb=30):

    # Need enough history
    if len(mem_list) < 8:
        return "NORMAL"

    # Ignore first 2 warm-up readings
    data = mem_list[2:]

    increases = 0
    drops = 0

    for i in range(1, len(data)):
        if data[i] > data[i - 1]:
            increases += 1
        elif data[i] < data[i - 1]:
            drops += 1

    total_growth = data[-1] - data[0]
    threshold_bytes = threshold_mb * 1024 * 1024

    # Leak conditions
    if (
        increases >= 0.7 * len(data) and
        drops == 0 and
        total_growth > threshold_bytes
    ):
        return "POSSIBLE_LEAK"

    return "NORMAL"
