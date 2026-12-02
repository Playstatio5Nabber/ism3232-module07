# Author: Sami Ali
import streamlit as st

from agent import SupportChatbot
from database import (
    all_estimates,
    approve_request,
    create_tables,
    estimates_by_plan,
    find_plan,
    plan_ids,
    query_all,
    reject_request,
    rename_plan,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import CrescentTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Use the selected model with an offline lookup fallback."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Keep dollar amounts from being interpreted as math."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)
st.title("Crescent Home Financing Demo")
st.caption("Fictional classroom examples. Enter sample information only.")
choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])
st.sidebar.caption(
    "If Ollama is not running, keyword rules answer instead. "
    "They can look up plans and estimates but cannot file a down payment change."
)

if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot(
        "Crescent", INSTRUCTIONS, CrescentTools(DB_FILE), KeywordModel()
    )
bot = st.session_state.bot
bot.model = make_model(choice)
chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])
    if "handoff_notice" in st.session_state:
        st.info(st.session_state.handoff_notice)
    user_message = st.chat_input(
        "Ask Crescent about a plan, saved estimate, or down payment change"
    )
    if user_message:
        st.session_state.pop("handoff_notice", None)
        before = len(bot.history)
        with st.spinner("Crescent is thinking..."):
            reply = bot.respond(user_message)
        # A handoff deliberately keeps the user's message out of history.
        if len(bot.history) == before:
            st.session_state.handoff_notice = reply
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.pop("notice"))
    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)
    if waiting == []:
        st.write("Nothing is waiting.")
    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])
        text_col.text(
            f"Request {number}: {request['estimate_id']} "
            f"to ${request['new_down_payment']:,.2f} down"
        )
        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()
        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Saved estimates")
    st.dataframe(all_estimates(DB_FILE))
    st.subheader("Estimates by plan")
    st.dataframe(estimates_by_plan(DB_FILE))
    st.subheader("Financing plans")
    st.dataframe(query_all(DB_FILE, "SELECT * FROM financing_plans ORDER BY plan_id"))
    st.subheader("Rename a financing plan")
    selected = st.selectbox("Plan", plan_ids(DB_FILE))
    with st.form("rename_plan"):
        name = st.text_input(
            "New plan name", value=find_plan(DB_FILE, selected)["name"]
        )
        if st.form_submit_button("Save"):
            try:
                rename_plan(DB_FILE, selected, name)
            except ValueError as error:
                st.error(str(error))
            else:
                st.session_state.notice = (
                    f"Plan {selected} is now named {name.strip()}."
                )
                st.rerun()
