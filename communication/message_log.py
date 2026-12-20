# Import required libraries
from dataclasses import dataclass
from typing import Any

# Define the structure of a message exchanged between agents
@dataclass
class Message:
    sender: str
    receiver: str
    message_type: str
    content: Any

class MessageLog:

    def __init__(self):
        self.messages = []

    def send_message(self, message):
        if message.message_type not in [
            "INFORM", "PROPOSE", "ACCEPT", "REJECT"
        ]:
            raise ValueError("Invalid message type")

        self.messages.append(message)

    def get_messages(self):
        return self.messages.copy()

    def get_messages_for(self, receiver):
        return [
            message for message in self.messages
            if message.receiver == receiver
        ]

    def get_booking_messages(
        self, booking_id, receiver=None, sender=None
    ):
        """Retrieve messages related to a specific booking."""

        matching_messages = []

        for message in self.messages:

            if not isinstance(message.content, dict):
                continue

            if message.content.get("booking_id") != booking_id:
                continue

            if receiver and message.receiver != receiver:
                continue

            if sender and message.sender != sender:
                continue

            matching_messages.append(message)

        return matching_messages

    # Display all messages exchanged between agents
    def display_messages(self):
        for message in self.messages:
            print(
                f"{message.sender} -> {message.receiver} "
                f"| {message.message_type} "
                f"| {message.content}"
            )

    def clear_booking_messages(self, booking_id):
        self.messages = [
            message for message in self.messages
            if not (
                isinstance(message.content, dict)
                and message.content.get("booking_id") == booking_id
            )
        ]