"""
Hardware detection and local AI model recommendation.
"""
import os
import platform
import psutil
from typing import Dict, Any

def get_system_hardware_info() -> Dict[str, Any]:
    """Inspects CPU, RAM, OS, and GPU to provide real hardware metrics."""
    # RAM in GB
    total_ram_gb = round(psutil.virtual_memory().total / (1024 ** 3), 2)
    available_ram_gb = round(psutil.virtual_memory().available / (1024 ** 3), 2)
    ram_usage_percent = psutil.virtual_memory().percent
    
    # CPU
    cpu_cores = psutil.cpu_count(logical=False) or os.cpu_count() or 4
    cpu_threads = psutil.cpu_count(logical=True) or 8
    cpu_usage_percent = psutil.cpu_percent(interval=None)
    cpu_name = platform.processor() or "x86_64 Processor"

    # OS
    os_name = f"{platform.system()} {platform.release()} ({platform.version()})"
    
    # Determine best recommended model
    # 4GB or less: qwen2.5:0.5b or qwen2.5:1.5b
    # 8GB - 12GB: qwen2.5:3b (Sweet spot for laptops)
    # 16GB+: qwen2.5:7b
    if total_ram_gb < 6.0:
        recommended_model = "qwen2.5:0.5b"
        model_tier = "Ultra Light (for low memory devices)"
        model_note = "Requires ~0.8 GB RAM. Fast execution on budget laptops."
    elif total_ram_gb < 12.0:
        recommended_model = "qwen2.5:3b"
        model_tier = "Balanced (Recommended for typical laptops)"
        model_note = "Requires ~2.5 GB RAM. Excellent reasoning and tool execution speed."
    else:
        recommended_model = "qwen2.5:7b"
        model_tier = "High Performance"
        model_note = "Requires ~5.2 GB RAM. Best accuracy for coding and complex tasks."

    return {
        "os": os_name,
        "cpu_name": cpu_name,
        "cpu_cores": cpu_cores,
        "cpu_threads": cpu_threads,
        "cpu_usage_percent": cpu_usage_percent,
        "total_ram_gb": total_ram_gb,
        "available_ram_gb": available_ram_gb,
        "ram_usage_percent": ram_usage_percent,
        "recommended_model": recommended_model,
        "model_tier": model_tier,
        "model_note": model_note,
        "candidate_models": [
            {"id": "qwen2.5:0.5b", "name": "Qwen 2.5 0.5B (Tiny)", "vram": "0.8 GB", "desc": "Lightest, fastest"},
            {"id": "qwen2.5:1.5b", "name": "Qwen 2.5 1.5B (Compact)", "vram": "1.4 GB", "desc": "Very fast, modest footprint"},
            {"id": "qwen2.5:3b", "name": "Qwen 2.5 3B (Standard)", "vram": "2.5 GB", "desc": "Recommended balance of speed & quality"},
            {"id": "qwen2.5:7b", "name": "Qwen 2.5 7B (Power)", "vram": "5.2 GB", "desc": "Deep reasoning & coding power"},
            {"id": "llama3.2:3b", "name": "Llama 3.2 3B", "vram": "2.6 GB", "desc": "Meta lightweight model"}
        ]
    }

