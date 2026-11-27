import time, os
import psutil

def snapshot():
    proc = psutil.Process(os.getpid())
    return {"cpu_percent": psutil.cpu_percent(interval=None),
            "rss_mb": proc.memory_info().rss / (1024 * 1024)}

def elapsed_ms(start):
    return (time.perf_counter() - start) * 1000
