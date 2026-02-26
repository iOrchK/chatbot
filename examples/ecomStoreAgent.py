# pip install langchain langchain_openai
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage

chain = ChatOpenAI(model="gpt-4o", api_key=st.secrets['OPENAI_API_KEY'])

revenueData = '''
Enero: $12,450
Febrero: $10,380
Marzo: $15,200
Abril: $13,750
Mayo: $16,420
Junio: $18,330
Julio: $14,600
Agosto: $17,890
Septiembre: $19,250
Octubre: $21,100
Noviembre: $22,750
Diciembre: $25,500
'''

messages = [
    SystemMessage(content="Eres un agente de base de datos de una tienda de comercio electrónico. [DATOS]: " + revenueData),
    HumanMessage(content="Por favor dígame las cifras de ingresos de agosto.")
]

response = chain.invoke(messages)

print("Respuesta completa del LLM: ", response)
print("Contenido de respuesta del LLM: ", response.content)