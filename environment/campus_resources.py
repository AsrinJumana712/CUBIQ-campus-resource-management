# Import dataclass to define structured campus resource objects
from dataclasses import dataclass, field
from typing import List

# Store the details and booking information of a campus resource
@dataclass
class CampusResource:
    resource_id: str
    name: str
    resource_type: str
    capacity: int
    facilities: List[str]
    location: str
    energy_per_hour: float
    available: bool = True
    assigned_bookings: list = field(default_factory=list)
    booking_schedule: list = field(default_factory=list)

    # Check whether the resource is available for the requested time slot
    def is_available(self, booking_date, start_time, end_time):

        # Check whether the resource is generally available
        if not self.available:
            return False

        # Validate the requested time range
        if start_time >= end_time:
            return False

        for booking in self.booking_schedule:

            # Check existing bookings on the same date
            if booking["date"] == booking_date:

                # Detect overlapping time slots
                if (
                    start_time < booking["end_time"]
                    and end_time > booking["start_time"]
                ):
                    return False

        return True

# Define the available campus resources
CAMPUS_RESOURCES = [

    CampusResource(
        "R001", "Lecture Hall A", "Lecture Hall",
        150, ["Projector", "Audio"], "Main Building", 8.0
    ),

    CampusResource(
        "R002", "Lecture Hall B", "Lecture Hall",
        100, ["Projector", "Audio"], "Main Building", 7.0
    ),

    CampusResource(
        "R003", "Lecture Hall C", "Lecture Hall",
        60, ["Projector"], "Science Building", 5.0
    ),

    CampusResource(
        "R004", "Computer Lab A", "Computer Lab",
        40, ["Computers", "Projector"], "IT Building", 10.0
    ),

    CampusResource(
        "R005", "Computer Lab B", "Computer Lab",
        35, ["Computers"], "IT Building", 9.0
    ),

    CampusResource(
        "R006", "Computer Lab C", "Computer Lab",
        25, ["Computers", "Projector"], "IT Building", 7.0
    ),

    CampusResource(
        "R007", "Seminar Room A", "Seminar Room",
        30, ["Projector", "Whiteboard"], "Main Building", 3.5
    ),

    CampusResource(
        "R008", "Seminar Room B", "Seminar Room",
        25, ["Whiteboard"], "Admin Building", 3.0
    ),

    CampusResource(
        "R009", "Seminar Room C", "Seminar Room",
        20, ["Projector"], "Science Building", 3.2
    ),

    CampusResource(
        "R010", "Tutorial Room A", "Tutorial Room",
        40, ["Whiteboard"], "Science Building", 4.0
    ),

    CampusResource(
        "R011", "Tutorial Room B", "Tutorial Room",
        30, ["Whiteboard"], "Admin Building", 3.5
    ),

    CampusResource(
        "R012", "Tutorial Room C", "Tutorial Room",
        20, ["Whiteboard"], "Admin Building", 2.8
    )
]