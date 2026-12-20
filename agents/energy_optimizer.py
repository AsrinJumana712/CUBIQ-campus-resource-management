# Import required libraries
from communication.message_log import Message

class EnergyOptimizerAgent:

    def __init__(self, message_log):
        self.message_log = message_log

    def calculate_duration(self, start_time, end_time):

        try:
            start_hour, start_minute = map(int, start_time.split(":"))
            end_hour, end_minute = map(int, end_time.split(":"))

            if not (
                0 <= start_hour <= 23
                and 0 <= end_hour <= 23
                and 0 <= start_minute <= 59
                and 0 <= end_minute <= 59
            ):
                raise ValueError("Invalid time values.")

            duration = (
                end_hour + end_minute / 60
                - start_hour - start_minute / 60
            )

            if duration <= 0:
                raise ValueError("End time must be later than start time.")

            return duration

        except (ValueError, AttributeError) as error:
            raise ValueError(
                "Invalid booking time. Use HH:MM format."
            ) from error

    # Recommend the resource with the lowest energy consumption
    def evaluate_energy(self, suitable_resources, request):

        if not suitable_resources:
            return None

        if any(
            resource.energy_per_hour < 0
            for resource in suitable_resources
        ):
            raise ValueError("Energy consumption cannot be negative.")

        duration = self.calculate_duration(
            request.start_time, request.end_time
        )

        recommended_resource = min(
            suitable_resources,
            key=lambda resource: resource.energy_per_hour
        )

        estimated_energy = (
            recommended_resource.energy_per_hour * duration
        )

        # Send structured recommendation to Booking Coordinator Agent
        self.message_log.send_message(
            Message(
                sender="Energy Optimizer Agent",
                receiver="Booking Coordinator Agent",
                message_type="PROPOSE",
                content={
                    "booking_id": request.booking_id,
                    "recommended_resource": recommended_resource.name,
                    "resource_id": recommended_resource.resource_id,
                    "estimated_energy": round(estimated_energy, 2),
                    "duration": duration
                }
            )
        )

        return recommended_resource