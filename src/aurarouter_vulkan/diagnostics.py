import subprocess
from .logging import get_logger

logger = get_logger(\"diagnostics\")

def run_diagnostic():
    \"\"\"Check for Vulkan support.\"\"\"
    logger.info(\"Starting Vulkan diagnostics...\")
    results = {
        \"vulkan_present\": False,
        \"vulkan_info\": \"\"
    }
    
    try:
        # Check for vulkaninfo command or similar
        vinfo = subprocess.check_output([\"vulkaninfo\", \"--summary\"], encoding='utf-8', stderr=subprocess.STDOUT)
        results[\"vulkan_present\"] = True
        results[\"vulkan_info\"] = \"Vulkan Summary Found\"
        logger.info(\"Vulkan support detected via vulkaninfo.\")
    except Exception:
        # Try a simpler check
        try:
            import os
            # Common linux vulkan loader
            if os.path.exists(\"/usr/lib/x86_64-linux-gnu/libvulkan.so.1\") or os.path.exists(\"/usr/lib/libvulkan.so.1\"):
                results[\"vulkan_present\"] = True
                logger.info(\"Vulkan loader found in system paths.\")
        except:
            pass
            
    return results
