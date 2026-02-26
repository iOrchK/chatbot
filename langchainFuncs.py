# pip install langchain langchain_openai
import streamlit as st
from langchain_openai import ChatOpenAI

from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
import pandas as pd

@st.cache_data
def load_df(input_csv):
    return pd.read_csv(input_csv)

def run_chain(user_input):
    df = load_df("ecommerce_transactions_2025.csv")
    print(df.head())

    llm = ChatOpenAI(model="gpt-4o", api_key=st.secrets["OPENAI_API_KEY"])

    # prompts
    # retrieval_prompt = ChatPromptTemplate.from_messages([
    #     ("system", 
    #     "Eres un asistente que genera únicamente expresiones válidas para df.query() en Python. "
    #     "Responde siempre en español. Todos los textos de interfaz (botones, etiquetas, tooltips) deben estar en español. "
    #     "Devuelve exclusivamente la expresión interna que irá dentro de df.query(), "
    #     "sin markdown, sin explicación, sin texto adicional."),
    #     ("human",
    #     "Basándonos en la siguiente entrada: '{input_text}', crea el query adecuado para filtrar "
    #     "y devolver resultados de un dataframe de Python (df.query()). "
    #     "El dataframe contiene columnas: {col_vals}")
    # ])
    # retrieval_prompt = retrieval_prompt.partial(col_vals = df.columns)
    retrieval_prompt = PromptTemplate.from_template(
        '''Based on the following input: '{input_text}', create the appropriate query to be used to filter and return results from a python dataframe (df. query)).
        The dataframe has column values '{col_vals}'. Only return the query to be used inside the df query function and nothing else.'''
    )
    retrieval_prompt = retrieval_prompt.partial(col_vals = df.columns)

    aggregation_prompt = PromptTemplate.from_template(
        '''Based on the following input: '{input_text}', decide which type of aggregation the user is looking for.
        Choose from 'mean', 'sum', 'count', 'max', or 'min' only. Only answer in one of these five values.'''
    )
    aggregation_col_prompt = PromptTemplate.from_template(
        '''Based on the following input: '{input_text} and the following dataframe column names '{col_vals}',
        decide which column values is the user is looking to aggregate.
        Only answer in one of the dataframe column names provided - no additional info before or after.'''
    )
    aggregation_col_prompt = aggregation_col_prompt.partial(col_vals = df.columns)

    # custom function
    def retrieve_data_func(query_string):
        print("Query String (Before): ", query_string)
        query_string = query_string.replace("```python", '')
        query_string = query_string.replace("```", '')
        query_string = query_string.strip()
        query_string = query_string[1:-1] # Don't use with ChatPromptTemplate
        print("Query String (After): ", query_string)

        data = df.query(query_string)

        return data
    
    def aggregate_func (input) :
        print (input)
        retrieved_df = input["retrieved_data"]
        agg_type = input["agg_type"]
        col_name = input["col_name"]
        col_name = str(col_name) # parse type: <class 'langchain_core.messages.base.TextAccessor'> to string

        if col_name not in retrieved_df.columns:
            raise ValueError(f"Column '{col_name}' not found")

        col_data = retrieved_df[col_name]

        if agg_type == "sum":
            return col_data.sum()
        elif agg_type == "mean":
            return col_data.mean()

    # runnableLambdas
    retrieve_data = RunnableLambda(retrieve_data_func)
    aggregate = RunnableLambda(aggregate_func)

    # chain
    retrieval_chain = retrieval_prompt | llm | StrOutputParser() | retrieve_data
    retrieval_chain_passthrough = RunnablePassthrough.assign(retrieved_data = retrieval_chain)

    # aggregation type chain
    aggregation_type_chain = aggregation_prompt | llm | StrOutputParser()
    aggregation_type_passthrough = RunnablePassthrough.assign(agg_type = aggregation_type_chain)

    # aggregation col chain
    aggregation_col_chain = aggregation_col_prompt | llm | StrOutputParser()
    aggregation_col_passthrough = RunnablePassthrough.assign(col_name = aggregation_col_chain)

    # aggregation chain
    aggregation_chain = aggregation_type_passthrough | aggregation_col_passthrough | aggregate
    
    chain = retrieval_chain_passthrough | aggregation_chain

    response = chain.invoke(user_input)
    print(response)

    return response