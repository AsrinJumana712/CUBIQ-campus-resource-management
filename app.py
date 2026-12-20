# Import required libraries
import streamlit as st
import sys
from pathlib import Path
from copy import deepcopy

# Get the root directory of the project
PROJECT_ROOT = Path(__file__).resolve().parent

# Add the project root to Python's search path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import the shared agent communication system
from communication.message_log import MessageLog

# Import the three intelligent agents
from agents.booking_coordinator import BookingCoordinatorAgent
from agents.energy_optimizer import EnergyOptimizerAgent
from agents.lab_equipment_allocator import LabEquipmentAllocatorAgent

from environment.campus_resources import CAMPUS_RESOURCES

# Import database functions for storing and retrieving bookings
from database.db_manager import create_table, get_bookings

st.set_page_config(
    page_title="CUBIQ",
    layout="wide"
)

def load_css():
    css_path = PROJECT_ROOT / "user_interface" / "style.css"
    with open(css_path, "r", encoding="utf-8") as file:

        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )
load_css()

create_table()

# Initialize campus resources only once per user session
if "resources" not in st.session_state:

    st.session_state.resources = deepcopy(CAMPUS_RESOURCES)

    # Restore previously saved bookings into resource schedules
    for booking in get_bookings():

        for resource in st.session_state.resources:

            if resource.name == booking["resource"]:

                # Restore the booking ID
                resource.assigned_bookings.append(
                    booking["booking_id"]
                )

                resource.booking_schedule.append({
                    "booking_id": booking["booking_id"],
                    "date": booking["date"],
                    "start_time": booking["start_time"],
                    "end_time": booking["end_time"]
                })
                break

# Store previously confirmed bookings in the session
if "booking_history" not in st.session_state:
    st.session_state.booking_history = get_bookings()

# Initialize the list of booking requests waiting for processing
if "pending_requests" not in st.session_state:
    st.session_state.pending_requests = []

# Create a shared message log for communication between agents
if "message_log" not in st.session_state:
    st.session_state.message_log = MessageLog()

# Initialize the Booking Coordinator Agent
if "booking_agent" not in st.session_state:
    st.session_state.booking_agent = BookingCoordinatorAgent(
        st.session_state.resources,
        st.session_state.message_log
    )


# Initialize the Energy Optimizer Agent
if "energy_agent" not in st.session_state:
    st.session_state.energy_agent = EnergyOptimizerAgent(
        st.session_state.message_log
    )


# Initialize the Lab Equipment Allocator Agent
if "equipment_agent" not in st.session_state:
    st.session_state.equipment_agent = LabEquipmentAllocatorAgent(
        st.session_state.message_log
    )

# Display the application name and description
st.sidebar.title("Campus Management")

st.sidebar.caption( "Intelligent Resource Management System" )

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "New Booking",
        "Agent Communication",
        "Performance Evaluation"
    ]
)

# Display the Dashboard page
if page == "Dashboard":
    from user_interface.Dashboard import show_dashboard
    show_dashboard()

# Display the New Booking page
elif page == "New Booking":
    from user_interface.New_Booking import show_new_booking
    show_new_booking()

# Display the Agent Communication page
elif page == "Agent Communication":
    from user_interface.Agent_Communication import show_agent_communication
    show_agent_communication()

# Display the Performance Evaluation page
elif page == "Performance Evaluation":
    from user_interface.Performance_Evaluation import show_performance_evaluation
    show_performance_evaluation()