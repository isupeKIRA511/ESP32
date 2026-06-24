SUPPORTED_COMMANDS = {
    "forward",
    "backward",
    "left",
    "right",
    "stop",
    "auto",
    "manual",
    "capture_image",
    "start_scan",
    "stop_scan",
}


def validate_command(command: str) -> bool:
    return command in SUPPORTED_COMMANDS

