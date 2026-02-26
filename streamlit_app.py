import streamlit as st
from ui_components import setupUI
from backend import setupBackend, displayCurrentPrompt, llmCall, streamLLMOutput, chainCall, chainCallOutput

# Setup the ui components
setupUI()

# Setup backend - client and messages list and also display the prev messages and reruns
client = setupBackend()

# Create a chat input field to allow the user to enter a message. This will display
# automatically at the bottom of the page.
if prompt := st.chat_input("¿Qué onda?"):
    # Store and display the current prompt.
    displayCurrentPrompt(prompt)

    # # Generate a response using the OpenAI API.
    # stream = llmCall(client)

    # # Stream the response to the chat and store the assistant message insisde messages list
    # streamLLMOutput(stream)

    # Run chain call
    chain_response = chainCall(prompt)

# Output chain response
    chainCallOutput(chain_response)
