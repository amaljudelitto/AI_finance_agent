import streamlit as st
from finance_agent import build_agent

st.set_page_config(page_title="AI Finance Assistant", layout="centered")
st.title("AI Finance Assistant")
st.caption("Ask about NSE stock prices, 20-day trends, portfolio values, or target price alerts.")

if "agent" not in st.session_state:
    try:
        st.session_state.agent = build_agent(model_name="gpt-4o")
        st.session_state.init_error = None
    except Exception as exc:
        st.session_state.agent = None
        st.session_state.init_error = str(exc)

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.session_state.init_error:
    st.error(st.session_state.init_error)
    st.stop()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("e.g., Check TCS price and whether it is above 3900")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Fetching market data..."):
            response = st.session_state.agent.invoke(prompt)
            answer = response["output"] if isinstance(response, dict) else str(response)
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
