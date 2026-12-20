import streamlit as st

def show_agent_communication():

    st.title("Agent Communication")
    st.write("View the messages exchanged between the intelligent agents.")

    message_log = st.session_state.message_log

    messages = message_log.get_messages()

    st.divider()

    # Message summary
    st.subheader("Communication Summary")

    col1, col2 = st.columns(2)

    col1.metric("Total Messages", len(messages))

    message_types = set(
        message.message_type for message in messages
    )

    col2.metric("Message Types", len(message_types))

    st.divider()

    # Display communication history
    st.subheader("Message History")

    if messages:

        for message in messages:

            with st.container(border=True):

                st.write(f"**From:** {message.sender}")
                st.write(f"**To:** {message.receiver}")

                st.write(
                    f"**Message Type:** {message.message_type}"
                )

                st.write(f"**Content:** {message.content}")

    else:
        st.info(
            "No agent communication messages available yet. "
            "Submit and process a booking request to see messages."
        )