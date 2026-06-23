import os
import sys
import traceback

os.environ["PYTHONIOENCODING"] = "utf-8"
sys.stdout.reconfigure(encoding='utf-8', errors='ignore')
sys.stderr.reconfigure(encoding='utf-8', errors='ignore')

import streamlit as st
from agent import build_agent

st.set_page_config(page_title="Intelligent Tutor", page_icon="🤖", layout="wide")

if "agent" not in st.session_state:
    st.session_state.agent = build_agent()
if "messages" not in st.session_state:
    st.session_state["messages"] = []

st.markdown("""
    <style>
    /* پس‌زمینه  */
    .stApp {
        background-image: linear-gradient(rgba(5, 10, 20, 0.8), rgba(5, 10, 20, 0.9)), 
                          url('https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1920&q=80') !important;
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
    }

    /* سایدبار (منوی سمت چپ) */
    [data-testid="stSidebar"] {
        background-color: rgba(10, 15, 25, 0.85) !important;
        backdrop-filter: blur(15px);
        border-right: 1px solid rgba(0, 229, 255, 0.3);
    }
    [data-testid="stSidebar"] * { color: #E0F7FA !important; }

    [data-testid="stSidebar"] .stButton > button {
        background-color: transparent !important; 
        color: #00E5FF !important;
        border: 1px solid #00E5FF !important;
        border-radius: 8px;
        transition: all 0.3s ease;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background-color: rgba(0, 229, 255, 0.1) !important;
        transform: scale(1.02);
    }


    div[data-testid="stChatMessage"] {
        background: rgba(15, 25, 45, 0.85) !important; /* پس‌زمینه سرمه‌ای/آبی شیشه‌ای تاریک */
        backdrop-filter: blur(10px);
        border: 1px solid rgba(0, 229, 255, 0.4) !important; /* حاشیه نئونی فیروزه‌ای */
        border-radius: 12px !important;
        padding: 15px 20px !important;
        margin-bottom: 15px !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.6) !important;
    }


    div[data-testid="stChatMessage"] * {
        color: #FFFFFF !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.8) !important;
        font-size: 15px !important;
        line-height: 1.7 !important;
    }


    div[data-testid="stChatMessage"] svg {
        fill: #00E5FF !important;
        color: #00E5FF !important;
    }


    div[data-testid="stChatInput"] {
        background-color: #FFFFFF !important;
        border: 2px solid #00E5FF !important;
        border-radius: 10px;
    }
    div[data-testid="stChatInput"] textarea {
        color: #000000 !important; 
        font-weight: bold !important; 
    }
    div[data-testid="stChatInput"] ::placeholder {
        color: #555555 !important;
    }
    </style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🧑‍💻 Student Profile")
    st.markdown("**Name:** Soheil")
    st.markdown("**Level:** Beginner") 
    
    st.markdown("---")
    if st.button("✨ ➕ New Chat", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()
        
    st.markdown("---")
    st.markdown("### 🗂️ Chat History")
    
    has_history = False
    for msg in reversed(st.session_state["messages"]):
        if msg["role"] == "user":
            has_history = True
            short_msg = msg["content"][:25] + "..." if len(msg["content"]) > 25 else msg["content"]
            st.caption(f"💬 {short_msg}")
    
    if not has_history:
        st.info("No conversation history yet.")

st.title("🤖 Intelligent Programming Tutor")
st.caption("Advanced AI Educational Assistant (Cyber-Tech Interface)")

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask your programming question here..."):
    
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Connecting to neural network... 🧠"):
            try:
                sys_prompt = """You are an intelligent and helpful educational programming assistant. Your primary goal is to help students learn programming effectively.

You have access to 8 specific tools.
CRITICAL INSTRUCTIONS:
- TOOL ARGUMENTS: You MUST translate any Persian user input into English BEFORE passing it as an argument to ANY tool. NEVER pass Persian characters to tools.
- STUDENT LEVEL: Always tailor your educational explanations, roadmaps, and code complexity to the student's level (e.g., Beginner, Intermediate, Advanced).
- FINAL RESPONSE: After receiving the result from any tool, or when answering general questions, you MUST ALWAYS write your final response to the user in fluent Persian (فارسی)."""
                
                # Window Memory
                window_messages = st.session_state["messages"][-5:]
                
                formatted_messages = [("system", sys_prompt)]
                for m in window_messages:
                    formatted_messages.append((m["role"], m["content"]))
                    
                inputs = {"messages": formatted_messages}
                
                response = st.session_state.agent.invoke(inputs)
                
                final_answer = response["messages"][-1].content
                st.session_state["messages"].append({"role": "assistant", "content": final_answer})
                
                st.rerun() 
                
            except Exception as e:
                st.error("An internal error occurred. Please check the logs below:")
                st.code(traceback.format_exc())