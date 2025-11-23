# observability/logger.py

class Logger:
    """Simple logger to track agent actions."""

    @staticmethod
    def log(message):
        print(f"[LOG] {message}")
