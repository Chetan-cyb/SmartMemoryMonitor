import psutil

def get_ram_info(unit="MB"):
    mem = psutil.virtual_memory()

    if unit.upper() == "GB":
        factor = 1024 ** 3
    else:
        factor = 1024 ** 2

    return {
        "total_ram": mem.total / factor,
        "used_ram": mem.used / factor,
        "available_ram": mem.available / factor
    }
