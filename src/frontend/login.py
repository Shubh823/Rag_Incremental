import os
import hmac

import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def login():

    if st.session_state.get("logged_in"):
        return True

    st.title("Northstar KnowledgeHub")
    st.subheader("Login")

    with st.form("login_form"):

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button("Login")

        if submitted:

            users = {
                os.getenv("OFFICER_USERNAME"): {
                    "password": os.getenv("OFFICER_PASSWORD"),
                    "role": "Claims Officer",
                    "user_id": "user_01",
                },
                os.getenv("REVIEWER_USERNAME"): {
                    "password": os.getenv("REVIEWER_PASSWORD"),
                    "role": "Claims Reviewer",
                    "user_id": "reviewer_01",
                },
            }

            user = users.get(username)

            if (
                user
                and user["password"]
                and hmac.compare_digest(password, user["password"])
            ):

                st.session_state["logged_in"] = True
                st.session_state["role"] = user["role"]
                st.session_state["user_id"] = user["user_id"]

                st.rerun()

            else:
                st.error("Invalid username or password.")

    return False


def logout():

    st.session_state.clear()
    st.rerun()
