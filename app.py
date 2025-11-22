import streamlit as st
import sys
import os

# Add current directory to path so we can import agent
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from agent import initialize_agent, DebugCallbackHandler
from langchain_core.callbacks import BaseCallbackHandler

@st.cache_resource(ttl=3600)
def get_agent():
    return initialize_agent()

agent = get_agent()

class StreamlitCallbackHandler(BaseCallbackHandler):
    def __init__(self, container):
        self.container = container

    def on_tool_start(self, serialized, input_str, **kwargs):
        self.container.info(f"🛠️ **Executing Tool:** `{serialized.get('name')}`")
        with self.container.expander("Input Code/Arguments", expanded=False):
            self.container.code(input_str)
    
    def on_tool_end(self, output, **kwargs):
        with self.container.expander("Tool Output", expanded=False):
            self.container.code(output)

    def on_tool_error(self, error, **kwargs):
        self.container.error(f"❌ Tool Error: {error}")

# Page configuration
st.set_page_config(
    page_title="Answertify",
    page_icon="💻",
    layout="centered"
)

# Custom CSS for a cleaner look
st.markdown("""
<style>
    .stChatMessage {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .stApp {
        background-color: #f8f9fa;
    }
    h1 {
        color: #2c3e50;
    }
</style>
""", unsafe_allow_html=True)

# Title and description
st.title("Answertify 💻")
st.markdown("Welcome! I'm your data analysis assistant. Ask me questions about your campaigns and data.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    avatar = "💻" if message["role"] == "assistant" else "🖊️"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("What would you like to know?"):
    # Display user message in chat message container
    st.chat_message("user", avatar="🖊️").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display assistant response in chat message container
    with st.chat_message("assistant", avatar="💻"):
        # Create a placeholder for the "thinking" process
        status_placeholder = st.empty()
        
        with st.spinner("Analyzing data..."):
            try:
                # Use a status container for tool outputs
                with st.status("Processing...", expanded=False) as status:
                    st_callback = StreamlitCallbackHandler(status)
                    
                    # Invoke the agent with the full chat history
                    response = agent.invoke(
                        {"messages": st.session_state.messages},
                        config={"callbacks": [DebugCallbackHandler(), st_callback]}
                    )
                    
                    status.update(label="Analysis Complete", state="complete", expanded=False)
                
                # Extract the last message content
                agent_response = response["messages"][-1].content
                
                st.markdown(agent_response)
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": agent_response})
                
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                import traceback
                traceback.print_exc()

