import os

START_SEQUENCE = "\033[90m"  # ANSI escape code for gray color
END_SEQUENCE = "\033[0m"  # ANSI escape code to reset color
def log(message):
    if os.getenv("DEBUG") == "True":
        print(f"  {START_SEQUENCE}{message}{END_SEQUENCE}")  # Print in gray color for visibility