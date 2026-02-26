import streamlit as st

def setupUI():
    # Sidebar with a dropdown to select a data source
    selected_data_source = st.sidebar.selectbox(
        "Selecciona la fuente de información",
        ("Tabla A", "Tabla B")
    )

    # Write out the selection
    st.write(f"Seleccionaste {selected_data_source}")

    # Show title and description.
    st.title("💬 Chatbot de análisis de comercio electrónico")
    st.write(
        "Este es un chatbot sencillo que utiliza el modelo GPT-4-o-mini de OpenAI para generar respuestas."
        "Este bot permite analizar datos y crear visualizaciones con lenguaje natural."
    )