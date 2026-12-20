import streamlit as st

from evaluation.performance import (
    calculate_acceptance_rate,
    calculate_total_energy,
    calculate_resource_utilization,
    fifo_allocation,
    intelligent_allocation
)

def show_performance_evaluation():

    st.title("Performance Evaluation")

    st.write( "Compare FIFO allocation with intelligent resource allocation." )

    # Sample campus resources
    resources = [
        {
            "name": "Computer Lab A",
            "type": "Computer Lab",
            "capacity": 40,
            "facilities": ["Computers", "Projector"],
            "energy_per_hour": 10.0
        },
        {
            "name": "Computer Lab B",
            "type": "Computer Lab",
            "capacity": 35,
            "facilities": ["Computers"],
            "energy_per_hour": 9.0
        },
        {
            "name": "Computer Lab C",
            "type": "Computer Lab",
            "capacity": 25,
            "facilities": ["Computers", "Projector"],
            "energy_per_hour": 7.0
        }
    ]

    # Sample booking requests
    requests = [
        {
            "type": "Computer Lab",
            "participants": 20,
            "facilities": ["Computers"],
            "duration": 1
        },
        {
            "type": "Computer Lab",
            "participants": 30,
            "facilities": ["Computers"],
            "duration": 2
        },
        {
            "type": "Computer Lab",
            "participants": 20,
            "facilities": ["Computers", "Projector"],
            "duration": 1
        },
        {
            "type": "Computer Lab",
            "participants": 35,
            "facilities": ["Computers"],
            "duration": 1
        }
    ]

    # Run both allocation methods
    fifo_bookings = fifo_allocation(requests, resources)

    intelligent_bookings = intelligent_allocation(
        requests, resources
    )

    # Calculate performance metrics
    fifo_acceptance = calculate_acceptance_rate(
        len(requests), len(fifo_bookings)
    )

    intelligent_acceptance = calculate_acceptance_rate(
        len(requests), len(intelligent_bookings)
    )

    fifo_energy = calculate_total_energy(fifo_bookings)

    intelligent_energy = calculate_total_energy(
        intelligent_bookings
    )

    fifo_utilization = calculate_resource_utilization(
        fifo_bookings, len(resources)
    )

    intelligent_utilization = calculate_resource_utilization(
        intelligent_bookings, len(resources)
    )

    # Display performance comparison
    st.divider()
    st.subheader("Performance Comparison")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### FIFO Allocation")

        st.metric(
            "Accepted Bookings",
            f"{len(fifo_bookings)} / {len(requests)}"
        )

        st.metric(
            "Acceptance Rate",
            f"{fifo_acceptance:.2f}%"
        )

        st.metric(
            "Energy Consumption",
            f"{fifo_energy:.2f} kWh"
        )

        st.metric(
            "Resource Utilization",
            f"{fifo_utilization:.2f}%"
        )

    with col2:

        st.markdown("### Intelligent Allocation")

        st.metric(
            "Accepted Bookings",
            f"{len(intelligent_bookings)} / {len(requests)}"
        )

        st.metric(
            "Acceptance Rate",
            f"{intelligent_acceptance:.2f}%"
        )

        st.metric(
            "Energy Consumption",
            f"{intelligent_energy:.2f} kWh"
        )

        st.metric(
            "Resource Utilization",
            f"{intelligent_utilization:.2f}%"
        )

    # Energy saving calculation
    st.subheader("Energy Saving")

    energy_saved = fifo_energy - intelligent_energy

    if fifo_energy > 0:
        saving_percentage = (
            energy_saved / fifo_energy
        ) * 100
    else:
        saving_percentage = 0

    col1, col2 = st.columns(2)

    col1.metric(
        "Energy Saved",
        f"{energy_saved:.2f} kWh"
    )

    col2.metric(
        "Energy Saving",
        f"{saving_percentage:.2f}%"
    )

    # Display allocation details
    st.divider()
    st.subheader("Allocation Details")

    st.markdown("**FIFO Allocation**")

    if fifo_bookings:

        for booking in fifo_bookings:
            st.write(
                f"- {booking['resource']} — "
                f"{booking['energy']:.2f} kWh"
            )

    else:
        st.info("No resources allocated using FIFO.")

    st.markdown("**Intelligent Allocation**")

    if intelligent_bookings:

        for booking in intelligent_bookings:
            st.write(
                f"- {booking['resource']} — "
                f"{booking['energy']:.2f} kWh"
            )

    else:
        st.info("No resources allocated using intelligent allocation.")

    st.caption(
        "Note: For this comparison, we used a small sample dataset to test both allocation methods. The results are based on these sample bookings, not on the actual bookings stored in the database."
    )