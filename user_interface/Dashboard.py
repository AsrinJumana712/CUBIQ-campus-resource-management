# Import required libraries
import streamlit as st
from datetime import date, time

def show_dashboard():

    st.title("Campus Resource Management")
    st.caption("Intelligent Multi-Agent System")

    resources = st.session_state.resources
    bookings = st.session_state.booking_history

    # Dashboard Overview
    st.subheader("Dashboard Overview")

    # Select a time slot to check resource availability
    with st.expander("Check availability for a specific time", expanded=False):

        col1, col2, col3 = st.columns(3)

        with col1:
            selected_date = st.date_input(
                "Date",
                value=date.today(),
                key="dashboard_date"
            )

        with col2:
            start_time = st.time_input(
                "Start Time",
                value=time(9, 0),
                key="dashboard_start"
            )

        with col3:
            end_time = st.time_input(
                "End Time",
                value=time(11, 0),
                key="dashboard_end"
            )

    if end_time <= start_time:
        st.error("End time must be later than start time.")
        return

    # Convert the selected date and times into the required string formats
    date_string = selected_date.strftime("%Y-%m-%d")
    start_string = start_time.strftime("%H:%M")
    end_string = end_time.strftime("%H:%M")

    available_resources = [
        resource for resource in resources
        if resource.is_available(
            date_string,
            start_string,
            end_string
        )
    ]

    # Display the main dashboard statistics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Resources",
        len(resources)
    )

    col2.metric(
        "Available Resources",
        len(available_resources)
    )

    col3.metric(
        "Confirmed Bookings",
        len(bookings)
    )

    st.caption(
        f"Availability checked for {date_string}, "
        f"{start_string} - {end_string}"
    )

    # Campus Resource Overview
    st.subheader("Campus Resource Overview")

    resource_data = []

    for resource in resources:

        status = (
            "Available"
            if resource.is_available(
                date_string,
                start_string,
                end_string
            )
            else "Unavailable"
        )

        resource_data.append({
            "Resource ID": resource.resource_id,
            "Resource Name": resource.name,
            "Type": resource.resource_type,
            "Capacity": resource.capacity,
            "Energy / Hour": resource.energy_per_hour,
            "Status": status
        })

    st.dataframe(
        resource_data,
        width="stretch",
        hide_index=True
    )

    # Booking History
    st.subheader("Booking History")

    if bookings:

        for booking in reversed(bookings):

            with st.expander(
                f"{booking['booking_id']} | "
                f"{booking['resource']} | "
                f"{booking['priority']} Priority"
            ):

                col1, col2 = st.columns(2)

                with col1:
                    st.write(
                        f"**Requester:** {booking['requester']}"
                    )
                    st.write(
                        f"**Resource:** {booking['resource']}"
                    )
                    st.write(
                        f"**Date:** {booking['date']}"
                    )

                with col2:
                    st.write(
                        f"**Time:** {booking['start_time']} - "
                        f"{booking['end_time']}"
                    )
                    st.write(
                        f"**Participants:** {booking['participants']}"
                    )
                    st.write(
                        f"**Priority:** {booking['priority']}"
                    )

                st.write(
                    f"**Energy Consumption:** "
                    f"{booking.get('energy', 0):.2f} kWh"
                )

    else:
        st.info("No confirmed bookings available.")