import datetime

import streamlit as st

from auth import check_password
from sheets import (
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
    FREQUENCIA_COLS,
    FREQUENCIA_REQUIRED,
    STATUS_FREQUENCIA,
    TIPO_ATIVIDADE,
    parse_option,
)

from style import apply_style

st.set_page_config(page_title="Frequência", page_icon="📅")

apply_style()

if not check_password():
    st.stop()

spreadsheet = connect()
sheet = spreadsheet.worksheet("Frequencia")

st.title("Registro de Frequência")
st.caption("Registre presenças em reuniões e atividades da célula.")

with st.form("form_frequencia", clear_on_submit=True):
    col1, col2 = st.columns(2)

    with col1:
        data_reuniao = st.date_input(
            "Data da Reunião *",
            format="DD/MM/YYYY",
        )
        tipo_atividade = st.selectbox("Tipo de Atividade", [""] + TIPO_ATIVIDADE)

    with col2:
        contato_opts = get_dropdown_options("Contatos")
        id_contato = st.selectbox(
            "Contato *",
            [""] + contato_opts,
        )
        status = st.selectbox("Status", [""] + STATUS_FREQUENCIA)

    observacao = st.text_area("Observação / Encaminhamentos")

    submitted = st.form_submit_button("Registrar Presença", width='stretch')

    if submitted:
        erros = []
        if not data_reuniao:
            erros.append("Data da Reunião")
        if not id_contato:
            erros.append("Contato")

        if erros:
            st.error(f"Campos obrigatórios: {', '.join(erros)}")
        else:
            novo_id = gerar_id_safe(sheet, "F")
            next_row = find_next_row(sheet)

            valores = {
                "id_frequencia": novo_id,
                "data_reuniao": data_reuniao.strftime("%d/%m/%Y"),
                "tipo_atividade": tipo_atividade,
                "id_contato": parse_option(id_contato),
                "status": status,
                "observacao_reuniao": escape_formula(observacao.strip()),
            }

            for campo, valor in valores.items():
                col_letra = FREQUENCIA_COLS[campo]
                write_cell(sheet, next_row, col_letra, valor)

            cid = parse_option(id_contato)
            nome = lookup_nome_contato(spreadsheet, cid)
            write_cell(sheet, next_row, "E", nome)

            if status == "Presente" and cid:
                update_contato_cell(
                    spreadsheet, cid, "N",
                    data_reuniao.strftime("%d/%m/%Y"),
                )

            st.success(f"Registro **{novo_id}** salvo com sucesso!")
            st.rerun()

st.divider()

st.subheader("Registros Recentes")
with st.spinner("Carregando..."):
    data = spreadsheet.worksheet("Frequencia").get_all_values()
    if len(data) > 1:
        headers = data[0]
        rows = data[1:]
        # Mostra os últimos 20 registros (mais recentes primeiro)
        rows = rows[-20:][::-1]
        import pandas as pd

        df = pd.DataFrame(rows, columns=headers)
        st.dataframe(df, width='stretch', hide_index=True)
    else:
        st.info("Nenhum registro de frequência ainda.")
