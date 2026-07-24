import platform, uuid

def get_device_id():
    return str(uuid.getnode()) + platform.node()