import datetime

import streamlit as st

from auth import check_password
from sheets import (
    add_days,
    connect,
    escape_formula,
    find_next_row,
    gerar_id_safe,
    get_dropdown_options,
    lookup_nome_contato,
    update_contato_cell,
    write_cell,
)
from utils import (
    CANAL,
    HISTORICO_COLS,
    HISTORICO_REQUIRED,
    RESULTADO,
    parse_option,
)

from style import apply_style

st.set_page_config(page_title="Histórico", page_icon="📝")

apply_style()

if not check_password():
    st.stop()

spreadsheet = connect()
sheet = spreadsheet.worksheet("Historico_Contatos")

st.title("Histórico de Interações")
st.caption("Registre cada abordagem ou conversa de acompanhamento.")

with st.form("form_historico", clear_on_submit=True):
    col1, col2 = st.columns(2)

    with col1:
        data_contato = st.date_input(
            "Data do Contato *",
            format="DD/MM/YYYY",
        )
        contato_opts = get_dropdown_options("Contatos")
        id_contato = st.selectbox(
            "Contato *",
            [""] + contato_opts,
        )
        canal = st.selectbox("Canal", [""] + CANAL)

    with col2:
        militante_opts = get_dropdown_options("Secretaria")
        id_militante = st.selectbox(
            "Militante que fez a abordagem",
            [""] + militante_opts,
        )
        resultado = st.selectbox("Resultado", [""] + RESULTADO)

    resumo = st.text_area("Resumo da Conversa")

    submitted = st.form_submit_button("Registrar Interação", width='stretch')

    if submitted:
        erros = []
        if not data_contato:
            erros.append("Data do Contato")
        if not id_contato:
            erros.append("Contato")

        if erros:
            st.error(f"Campos obrigatórios: {', '.join(erros)}")
        else:
            novo_id = gerar_id_safe(sheet, "H")
            next_row = find_next_row(sheet)

            valores = {
                "id_interacao": novo_id,
                "data_contato": data_contato.strftime("%d/%m/%Y"),
                "id_contato": parse_option(id_contato),
                "id_militante": parse_option(id_militante),
                "canal": canal,
                "resultado": resultado,
                "resumo_conversa": escape_formula(resumo.strip()),
            }

            for campo, valor in valores.items():
                col_letra = HISTORICO_COLS[campo]
                write_cell(sheet, next_row, col_letra, valor)

            cid = parse_option(id_contato)
            nome = lookup_nome_contato(spreadsheet, cid)
            write_cell(sheet, next_row, "D", nome)

            if cid:
                data_fmt = data_contato.strftime("%d/%m/%Y")
                update_contato_cell(spreadsheet, cid, "L", data_fmt)
                dt_indicada = add_days(data_fmt, 15)
                update_contato_cell(spreadsheet, cid, "M", dt_indicada)

            st.success(f"Interação **{novo_id}** registrada!")
            st.rerun()

st.divider()

st.subheader("Registros Recentes")
with st.spinner("Carregando..."):
    data = sheet.get_all_values()
    if len(data) > 1:
        headers = data[0]
        rows = data[1:]
        rows = rows[-20:][::-1]
        import pandas as pd

        df = pd.DataFrame(rows, columns=headers)
        st.dataframe(df, width='stretch', hide_index=True)
    else:
        st.info("Nenhuma interação registrada ainda.")
