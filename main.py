"""Main entry point for the UNIMAS Food Court website."""
from server import start_server


if __name__ == "__main__":
    start_server(open_browser=True)
