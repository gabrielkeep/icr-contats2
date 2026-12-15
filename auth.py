import streamlit as st


def check_password() -> bool:
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if st.session_state.authenticated:
        return True

    st.title("Login - Célula ICR")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        password = st.text_input("Senha", type="password", key="login_password")
        if st.button("Entrar", width='stretch'):
            if password == st.secrets["APP_PASSWORD"]:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Senha incorreta")

    return False
