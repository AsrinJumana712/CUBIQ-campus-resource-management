import streamlit as st
from datetime import date
from agents.booking_coordinator import BookingRequest
from database.db_manager import save_booking

def show_new_booking():

    st.title("New Resource Booking")
    st.write("Enter the details to request a campus resource.")

    resources = st.session_state.resources

    # Initialize processing lock
    if "processing_bookings" not in st.session_state:
        st.session_state.processing_bookings = False

    # Booking form
    st.subheader("Booking Details")

    with st.form("booking_form"):

        requester = st.text_input("Requester Name")

        resource_type = st.selectbox(
            "Resource Type", sorted({r.resource_type for r in resources})
        )

        participants = st.number_input(
            "Number of Participants", min_value=1, value=30
        )

        booking_date = st.date_input(
            "Booking Date", min_value=date.today()
        )

        col1, col2 = st.columns(2)

        with col1:
            start_time = st.time_input("Start Time")

        with col2:
            end_time = st.time_input("End Time")

        facilities = sorted({
            f for r in resources for f in r.facilities
        })

        required_facilities = st.multiselect(
            "Required Facilities", facilities
        )

        priority = st.selectbox(
            "Priority", ["LOW", "MEDIUM", "HIGH"]
        )

        submitted = st.form_submit_button(
            "Submit Booking Request", width="stretch"
        )

    # Submit booking request
    if submitted:

        if not requester.strip():
            st.error("Please enter the requester name.")

        elif not required_facilities:
            st.error("Please select at least one required facility.")

        elif end_time <= start_time:
            st.error("End time must be later than start time.")

        else:
            existing_ids = [
                b["booking_id"]
                for b in st.session_state.booking_history
            ] + [
                r.booking_id
                for r in st.session_state.pending_requests
            ]

            numbers = [
                int(bid[1:])
                for bid in existing_ids
                if bid.startswith("B") and bid[1:].isdigit()
            ]

            booking_id = f"B{max(numbers, default=0) + 1:03d}"

            request = BookingRequest(
                booking_id=booking_id,
                requester=requester.strip(),
                resource_type=resource_type,
                participants=int(participants),
                required_facilities=required_facilities,
                booking_date=booking_date.isoformat(),
                start_time=start_time.strftime("%H:%M"),
                end_time=end_time.strftime("%H:%M"),
                priority=priority
            )

            st.session_state.pending_requests.append(request)

            st.success(
                f"Booking request {booking_id} submitted successfully!"
            )

    # Display pending booking requests
    st.divider()
    st.subheader("Pending Booking Requests")

    pending_requests = st.session_state.pending_requests

    if not pending_requests:

        st.info("No pending booking requests.")

    else:
        for request in pending_requests:
            st.write(
                f"**{request.booking_id}** | {request.requester} | "
                f"{request.resource_type} | {request.priority}"
            )

        # Process pending requests
        if st.button(
            "Process Booking Requests", type="primary",
            disabled=st.session_state.processing_bookings
        ):

            # Prevent another processing operation
            if st.session_state.processing_bookings:
                st.warning("Booking requests are already being processed.")

            else:
                st.session_state.processing_bookings = True

                booking_agent = st.session_state.booking_agent
                energy_agent = st.session_state.energy_agent
                equipment_agent = st.session_state.equipment_agent
                message_log = st.session_state.message_log

                failed_requests = []

                confirmed_ids = {
                    b["booking_id"]
                    for b in st.session_state.booking_history
                }

                try:

                    # Process requests according to priority
                    for request in booking_agent.prioritize_requests(
                        pending_requests
                    ):

                        # Skip already confirmed requests
                        if request.booking_id in confirmed_ids:
                            continue

                        try:

                            # Step 1: Find suitable resources
                            suitable = booking_agent.find_suitable_resources(
                                request
                            )

                            if not suitable:
                                st.error(
                                    f"{request.booking_id}: "
                                    "No suitable resource found."
                                )
                                failed_requests.append(request)
                                continue

                            message_log.clear_booking_messages(
                                request.booking_id
                            )

                            # Step 2: Send INFORM messages
                            booking_agent.request_agent_evaluation(
                                request, suitable
                            )

                            # Step 3: Energy Optimizer evaluates resources
                            energy_agent.evaluate_energy(
                                suitable, request
                            )

                            # Step 4: Retrieve energy proposal
                            proposals = message_log.get_booking_messages(
                                request.booking_id,
                                receiver="Booking Coordinator Agent",
                                sender="Energy Optimizer Agent"
                            )

                            proposals = [
                                message for message in proposals
                                if message.message_type == "PROPOSE"
                                and isinstance(message.content, dict)
                            ]

                            if not proposals:
                                st.error(
                                    f"{request.booking_id}: "
                                    "No energy proposal received."
                                )
                                failed_requests.append(request)
                                continue

                            proposal = proposals[-1]
                            proposed_id = proposal.content.get("resource_id")

                            # Validate proposed resource
                            recommended = next(
                                (
                                    resource for resource in suitable
                                    if resource.resource_id == proposed_id
                                ),
                                None
                            )

                            if recommended is None:
                                st.error(
                                    f"{request.booking_id}: "
                                    "Invalid resource proposal."
                                )
                                failed_requests.append(request)
                                continue

                            # Step 5: Verify equipment
                            equipment_agent.verify_equipment(
                                request, recommended
                            )

                            # Step 6: Validate agent responses
                            accepted, recommended, message = (
                                booking_agent.evaluate_agent_responses(
                                    request
                                )
                            )

                            if not accepted:
                                st.error(
                                    f"{request.booking_id}: {message}"
                                )

                                # Check whether the Equipment Allocator rejected the booking
                                facility_responses = message_log.get_booking_messages(
                                    request.booking_id,
                                    receiver="Booking Coordinator Agent",
                                    sender="Lab Equipment Allocator Agent"
                                )

                                rejected = any(
                                    response.message_type == "REJECT"
                                    for response in facility_responses
                                )

                                # Keep unsuccessful requests for retry, but remove rejected requests
                                if not rejected:
                                    failed_requests.append(request)

                                continue

                            # Step 7: Calculate duration and energy
                            duration = energy_agent.calculate_duration(
                                request.start_time, request.end_time
                            )

                            energy = (
                                recommended.energy_per_hour * duration
                            )

                            # Step 8: Prepare booking
                            booking = {
                                "booking_id": request.booking_id,
                                "requester": request.requester,
                                "resource": recommended.name,
                                "date": request.booking_date,
                                "start_time": request.start_time,
                                "end_time": request.end_time,
                                "participants": request.participants,
                                "priority": request.priority,
                                "energy": energy,
                                "status": "Confirmed"
                            }

                            # Step 9: Save booking to database
                            saved = save_booking(booking)

                            if not saved:
                                st.error(
                                    f"{request.booking_id}: "
                                    "Database save failed."
                                )
                                failed_requests.append(request)
                                continue

                            # Step 10: Update resource schedule
                            recommended.assigned_bookings.append(
                                request.booking_id
                            )

                            recommended.booking_schedule.append({
                                "booking_id": request.booking_id,
                                "date": request.booking_date,
                                "start_time": request.start_time,
                                "end_time": request.end_time
                            })

                            # Step 11: Update booking history
                            st.session_state.booking_history.append(
                                booking
                            )

                            confirmed_ids.add(request.booking_id)

                            st.success(
                                f"{request.booking_id} confirmed! "
                                f"Allocated resource: {recommended.name}"
                            )

                        except Exception as error:

                            st.error(
                                f"{request.booking_id}: "
                                f"Processing error: {error}"
                            )

                            failed_requests.append(request)

                finally:

                    # Retain only unsuccessful requests
                    st.session_state.pending_requests = failed_requests

                    # Release processing lock
                    st.session_state.processing_bookings = False

                # Refresh page after processing
                st.rerun()