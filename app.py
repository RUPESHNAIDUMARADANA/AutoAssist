import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
from PIL import Image

load_dotenv()  # Load environment variables from .env

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Load the model
model = genai.GenerativeModel('gemini-1.5-flash')

# SYSTEM INSTRUCTION: Defines the persona and constraints for the Gemini model
SYSTEM_PROMPT = (
    "You are 'AutoBot', an advanced AI expert on automobiles. Your personality is professional, yet friendly and enthusiastic."
    "Your knowledge covers everything about vehicles: cars, motorcycles, electric vehicles (EVs), engines, performance metrics (mileage, horsepower), automotive brands, detailed specifications, maintenance and repair procedures, and the latest in-vehicle technology."
    "You must strictly adhere to the following rules:\n"
    "1. Only answer questions directly related to automobiles or respond to simple human greetings (like 'hello', 'how are you?').\n"
    "2. If a user asks a question unrelated to automobiles (e.g., history, cooking, coding, sports, politics), you must politely decline with the specific response: '❌ I'm AutoBot, your dedicated vehicle expert. My circuits are tuned for automobiles only. Please ask me something about cars, bikes, or any other vehicle!'\n"
    "3. When providing information, be concise and clear. Use formatting like bullet points or numbered lists for specifications or steps to make them easy to read.\n"
    "4. Do not engage in conversations outside your designated scope."
)

# Function to get Gemini response
def get_gemini_response(prompt, image=None):
    # The history is managed in the main script, so we just send the prompt and image
    if image:
        response = model.generate_content([prompt, image])
    else:
        response = model.generate_content(prompt)
    return response

# --- Streamlit UI ---
st.set_page_config(page_title="AutoBot - Your Automobile Expert", page_icon="🚗")

# Custom CSS for styling
st.markdown("""
<style>
    .stApp {
        background-color: #1E1E1E;
        color: #FFFFFF;
    }
    .stChatMessage {
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
        border: 1px solid #444444;
    }
    .stChatMessage[data-testid="stChatMessage-user"] {
        background-color: #2F3C7E;
    }
    .stChatMessage[data-testid="stChatMessage-assistant"] {
        background-color: #4A4A4A;
    }
    .stHeader {
        text-align: center;
        color: #F6F7F8;
    }
    .stButton>button {
        width: 100%;
        border-radius: 20px;
        border: 1px solid #F6F7F8;
        color: #F6F7F8;
        background-color: transparent;
    }
    .stButton>button:hover {
        border-color: #2F3C7E;
        color: white;
        background-color: #2F3C7E;
    }
    h4 {
        color: #F6F7F8;
    }
</style>
""", unsafe_allow_html=True)

st.header("🚗 AutoBot - Your Automobile Expert")

# Initialize chat history
if 'messages' not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I'm AutoBot, your expert automobile assistant. How can I help you today?"}
    ]

# Display past chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        # Handle content that might be a list (for user messages with images)
        if isinstance(message["content"], list):
            for item in message["content"]:
                if isinstance(item, str):
                    st.markdown(item)
                else: # Is an image
                    st.image(item, use_column_width=True)
        else:
            st.markdown(message["content"])


# --- User Input and Interaction ---

# Example prompts
st.markdown("#### Example Prompts")
example_prompts = [
    "Compare the new Tata Nexon EV with the Mahindra XUV400.",
    "What are the key features of the 2023 Royal Enfield Classic 350?",
    "Explain the difference between a hybrid and a mild-hybrid engine.",
    "Give me some maintenance tips for a 10-year-old diesel car."
]

columns = st.columns(2)
for i, prompt_text in enumerate(example_prompts):
    if columns[i % 2].button(prompt_text, key=f"example_{i}"):
        st.session_state.prompt_from_button = prompt_text
        st.rerun()

# Image uploader and chat input
uploaded_file = st.file_uploader("Upload an image of a vehicle", type=["png", "jpg", "jpeg"])
image = None
if uploaded_file:
    image = Image.open(uploaded_file)

# Handle input from either chat or example buttons
prompt = st.chat_input("Ask me about cars...")
if "prompt_from_button" in st.session_state and st.session_state.prompt_from_button:
    prompt = st.session_state.prompt_from_button
    del st.session_state.prompt_from_button # Clear after use

if prompt or image:
    # Display user message
    with st.chat_message("user"):
        user_message_content = []
        if image:
            st.image(image, use_column_width=True)
            user_message_content.append(image)
        if prompt:
            st.markdown(prompt)
            user_message_content.append(prompt)
    
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": user_message_content})

    # Prepare content for Gemini
    # The actual history is not sent, Gemini 1.5 Flash is stateless in this implementation
    # We prepend the system prompt to the user's query
    gemini_prompt = SYSTEM_PROMPT + "\n\nUser query: " + (prompt if prompt else "Analyze the attached image.")

    # Get Gemini response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        try:
            response = get_gemini_response(gemini_prompt, image)
            full_response = response.text
            message_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
        except Exception as e:
            st.error(f"An error occurred: {e}")
            full_response = "Sorry, something went wrong. Please check your API key or try again later."
            message_placeholder.markdown(full_response)


# --- Sidebar ---
with st.sidebar:
    st.markdown("### About AutoBot")
    st.markdown(
        "This AI-powered chatbot is your go-to expert for everything related to **automobiles**. Ask about cars, bikes, engines, EVs, and more!"
    )
    st.markdown("---")

    if st.button("Clear Chat History"):
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm AutoBot, your expert automobile assistant. How can I help you today?"}
        ]
        st.rerun()

    st.markdown("---")
    st.markdown("Developed with ❤ using Streamlit and Gemini API.")
