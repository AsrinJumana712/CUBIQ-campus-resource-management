# Import required libraries
from dataclasses import dataclass
from datetime import datetime
from typing import List
from communication.message_log import Message
from config import PRIORITY_LEVELS

# Stores all information related to a booking request
@dataclass
class BookingRequest:
    booking_id: str
    requester: str
    resource_type: str
    participants: int
    required_facilities: List[str]
    booking_date: str
    start_time: str
    end_time: str
    priority: str

class BookingCoordinatorAgent:

    # Store available campus resources and the shared message log
    def __init__(self, campus_resources, message_log):
        self.campus_resources = campus_resources
        self.message_log = message_log

    def prioritize_requests(self, requests):
        """Sort booking requests according to priority."""

        return sorted(
            requests,
            key=lambda request: PRIORITY_LEVELS.get(
                request.priority, 0
            ),
            reverse=True
        )

    def find_suitable_resources(self, request):
        """
        Find resources matching resource type, capacity
        and booking availability.

        Facility verification is delegated to the
        Lab Equipment Allocator Agent.
        """

        # Convert the requested time strings into time objects
        try:
            start = datetime.strptime(
                request.start_time, "%H:%M"
            ).time()

            end = datetime.strptime(
                request.end_time, "%H:%M"
            ).time()

            # Reject requests where the end time is not after the start time
            if end <= start:
                return []

        except (ValueError, TypeError):
            return []

        # Reject requests with an invalid participant count
        if request.participants <= 0:
            return []

        suitable_resources = []

        # Check each campus resource against the booking requirements
        for resource in self.campus_resources:

            if resource.resource_type != request.resource_type:
                continue

            if resource.capacity < request.participants:
                continue

            is_available = True

            for booking in resource.booking_schedule:

                # Ignore bookings made on different dates
                if booking["date"] != request.booking_date:
                    continue

                existing_start = datetime.strptime(
                    booking["start_time"], "%H:%M"
                ).time()

                existing_end = datetime.strptime(
                    booking["end_time"], "%H:%M"
                ).time()

                # Check whether the requested time overlaps an existing booking
                if start < existing_end and end > existing_start:
                    is_available = False
                    break

            if is_available:
                suitable_resources.append(resource)

        return suitable_resources

    def request_agent_evaluation(self, request, suitable_resources):
        """Send booking information to the other agents."""

        # Prepare candidate resource details to share with the other agents
        resource_details = [
            {
                "resource_id": resource.resource_id,
                "resource_name": resource.name
            }
            for resource in suitable_resources
        ]

        # Send booking information to the Energy Optimizer Agent
        self.message_log.send_message(
            Message(
                sender="Booking Coordinator Agent",
                receiver="Energy Optimizer Agent",
                message_type="INFORM",
                content={
                    "booking_id": request.booking_id,
                    "candidate_resources": resource_details,
                    "booking_duration": {
                        "start_time": request.start_time,
                        "end_time": request.end_time
                    },
                    "message": "Evaluate energy consumption."
                }
            )
        )

        # Send booking information to the Lab Equipment Allocator Agent
        self.message_log.send_message(
            Message(
                sender="Booking Coordinator Agent",
                receiver="Lab Equipment Allocator Agent",
                message_type="INFORM",
                content={
                    "booking_id": request.booking_id,
                    "candidate_resources": resource_details,
                    "required_facilities": request.required_facilities,
                    "message": "Verify required facilities."
                }
            )
        )

    def evaluate_agent_responses(self, request):
        """Validate responses from the other agents."""

        coordinator = "Booking Coordinator Agent"

        # Retrieve messages addressed to the Booking Coordinator for this request
        responses = self.message_log.get_booking_messages(
            request.booking_id,
            receiver=coordinator
        )

        proposals = [
            message for message in responses
            if message.sender == "Energy Optimizer Agent"
            and message.message_type == "PROPOSE"
            and isinstance(message.content, dict)
        ]

        facility_responses = [
            message for message in responses
            if message.sender == "Lab Equipment Allocator Agent"
            and message.message_type in ["ACCEPT", "REJECT"]
            and isinstance(message.content, dict)
        ]

        # Check whether the Energy Optimizer has sent a proposal
        if not proposals:
            return False, None, "No energy proposal received."

        # Check whether the Equipment Allocator has verified the facilities
        if not facility_responses:
            return False, None, "No facility verification response received."

        proposal = proposals[-1]
        facility_response = facility_responses[-1]

        # Handle rejection from Equipment Allocator
        if facility_response.message_type == "REJECT":
            missing_facilities = facility_response.content.get(
                "missing_facilities", []
            )

            return (
                False,
                None,
                f"Required facilities are missing: {missing_facilities}"
            )

        # Check proposed and verified resource IDs
        proposed_id = proposal.content.get("resource_id")
        verified_id = facility_response.content.get("resource_id")

        if not proposed_id:
            return False, None, "Invalid energy proposal."

        if proposed_id != verified_id:
            return (
                False,
                None,
                "Agent responses refer to different resources."
            )

        # Find the proposed resource
        recommended_resource = next(
            (
                resource for resource in self.campus_resources
                if resource.resource_id == proposed_id
            ),
            None
        )

        if recommended_resource is None:
            return False, None, "Proposed resource was not found."

        # Verify equipment availability
        if facility_response.content.get("equipment_available") is not True:
            return False, None, "Facility verification was unsuccessful."

        return (
            True,
            recommended_resource,
            "Agent evaluation successful."
        )