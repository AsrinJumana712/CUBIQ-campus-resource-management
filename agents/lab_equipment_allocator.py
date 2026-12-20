# Import the message class for communication between agents
from communication.message_log import Message

# Verify equipment and facility requirements for booking requests
class LabEquipmentAllocatorAgent:

    def __init__(self, message_log):
        self.message_log = message_log

    # Check whether the resource has all required facilities
    def verify_equipment(self, request, recommended_resource):

        # Reject verification if no resource was recommended
        if recommended_resource is None:
            return False

        missing_facilities = [
            facility
            for facility in request.required_facilities
            if facility not in recommended_resource.facilities
        ]

        # Determine verification result
        equipment_available = not missing_facilities

        message_type = "ACCEPT" if equipment_available else "REJECT"

        # Prepare structured verification information
        content = {
            "booking_id": request.booking_id,
            "resource_id": recommended_resource.resource_id,
            "resource_name": recommended_resource.name,
            "equipment_available": equipment_available,
            "missing_facilities": missing_facilities,
            "message": (
                "All required facilities are available."
                if equipment_available
                else "Some required facilities are missing."
            )
        }

        self.message_log.send_message(
            Message(
                sender="Lab Equipment Allocator Agent",
                receiver="Booking Coordinator Agent",
                message_type=message_type,
                content=content
            )
        )
        return equipment_available