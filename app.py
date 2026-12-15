import streamlit as st
from auth import check_password
from style import apply_style

st.set_page_config(
    page_title="Célula ICR",
    page_icon="✊",
    layout="wide",
)

apply_style()

if not check_password():
    st.stop()

st.title("Sistema de Contatos — Célula ICR")

st.markdown("""
Use o **menu lateral** (seta no canto superior esquerdo) para navegar entre as seções:

| Seção | Função |
|---|---|
| **Contatos** | Cadastro, listagem e edição de contatos |
| **Frequência** | Registro de presença em reuniões e atividades |
| **Histórico** | Registro de abordagens e interações |
| **Militantes / Secretarias** | Cadastro de militantes e vínculo com secretarias |
""")
st.info("Selecione uma página no menu lateral para começar.")
