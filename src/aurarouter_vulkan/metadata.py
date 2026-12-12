"""Backend metadata for AuraRouter"""

METADATA = {
    "package_name": "aurarouter-vulkan",
    "flavor": "Vulkan",
    "compute_type": "GPU (Generic)",
    "llama_cpp_build": "b13171",
    "is_gpu": True
}

def get_info():
    return METADATA
