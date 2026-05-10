import time
import tracemalloc


def measure_execution_time(function, *args, **kwargs):
    """Run a function and return its result with elapsed time in seconds."""
    start_time = time.perf_counter()
    result = function(*args, **kwargs)
    end_time = time.perf_counter()

    return result, end_time - start_time


def measure_peak_memory(function, *args, **kwargs):
    """
    Run a function and measure execution time with peak memory usage.

    tracemalloc tracks Python memory allocations while the function runs.
    Peak memory is returned in megabytes.
    """
    tracemalloc.start()
    start_time = time.perf_counter()

    try:
        result = function(*args, **kwargs)
        end_time = time.perf_counter()
        current_memory, peak_memory = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    elapsed_time = end_time - start_time
    peak_memory_mb = peak_memory / (1024 * 1024)

    return result, elapsed_time, peak_memory_mb


def calculate_speedup(baseline_time, optimized_time):
    """Calculate speedup between a baseline and an optimized algorithm."""
    if optimized_time == 0:
        return None

    return baseline_time / optimized_time
