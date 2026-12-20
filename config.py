from pathlib import Path

# Define the application name
SYSTEM_NAME = "Intelligent Campus Resource Management System"

# Define the names of the three intelligent agents
AGENT_NAMES = [
    "Booking Coordinator Agent",
    "Energy Optimizer Agent",
    "Lab Equipment Allocator Agent"
]

# Define the message types used for agent communication
MESSAGE_TYPES = [
    "INFORM",
    "PROPOSE",
    "ACCEPT",
    "REJECT"
]

# Assign numerical values to booking priority levels
PRIORITY_LEVELS = {
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3
}

# Get the absolute path of the directory containing this file.
PROJECT_ROOT = Path(__file__).resolve().parent

# Define the SQLite database location.
DATABASE_PATH = PROJECT_ROOT / "database" / "campus.db"

# Convert the Path object into a string for SQLite compatibility.
DATABASE_NAME = str(DATABASE_PATH)