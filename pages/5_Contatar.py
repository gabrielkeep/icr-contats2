import streamlit as st
import pandas as pd

from auth import check_password
from sheets import (
    connect,
    find_row_by_id,
    get_sheet_data,
    write_cell,
)
from utils import parse_option
from style import apply_style

st.set_page_config(page_title="Contatar", page_icon="📞")

apply_style()

if not check_password():
    st.stop()

spreadsheet = connect()
contatar_sheet = spreadsheet.worksheet("Contatar")

tab1, tab2 = st.tabs(["Pendentes", "Todos"])

# ============================================================
# TAB 1 — PENDENTES (contato realizado != "sim")
# ============================================================
with tab1:
    st.subheader("Contatos Pendentes")
    st.caption("Membros que precisam ser contatados na ação atual.")

    data = get_sheet_data("Contatar")
    if data.empty:
        st.info("Nenhum contato na lista.")
    else:
        id_col = data.columns[0]
        nome_col = data.columns[1] if len(data.columns) > 1 else id_col

        # Filtrar pendentes (col H != "sim")
        col_h = None
        for c in data.columns:
            if "realizado" in c.lower():
                col_h = c
                break

        if col_h:
            pending = data[data[col_h].astype(str).str.lower() != "sim"]
        else:
            pending = data

        if pending.empty:
            st.info("Todos os contatos já foram realizados.")
        else:
            # Tabela de pendentes
            view_cols = [c for c in pending.columns if c.lower() in [
                "id", "nome", "telefone", "última reunião", "obsrevação",
                "quando contatar?", "contato realizado?", "responsável contato",
            ]]
            available = [c for c in view_cols if c in pending.columns]
            if not available:
                available = pending.columns.tolist()

            df_view = pending[available]
            st.dataframe(df_view, width='stretch', hide_index=True)
            st.caption(f"Total: {len(pending)} pendente(s)")

            # Formulário para atualizar
            st.divider()
            st.subheader("Registrar Contato Realizado")

            options = [
                f"{r[id_col]} - {r[nome_col]}"
                for _, r in pending.iterrows()
            ]

            selected = st.selectbox(
                "Selecionar contato",
                [""] + options,
                key="contatar_select",
            )

            if selected:
                sid = parse_option(selected)
                current = pending[pending[id_col] == sid]

                if not current.empty:
                    row = current.iloc[0]
                    nome_ctx = row[nome_col] if nome_col in row else sid
                    obs_ctx = ""
                    if "obsrevação" in row:
                        obs_ctx = str(row["obsrevação"]) if row["obsrevação"] else ""

                    resp_atual = ""
                    if col_h and col_h in row:
                        resp_atual = str(row[col_h]).lower() if row[col_h] else ""

                    res_atual = ""
                    for c in data.columns:
                        if c.lower() == "resultado":
                            res_atual = str(row[c]) if row[c] else ""
                            break

                    resp_col_val = ""
                    for c in data.columns:
                        if "responsável" in c.lower():
                            resp_col_val = str(row[c]) if row[c] else ""
                            break

                    with st.form("form_contatar"):
                        st.markdown(f"**Contato:** {nome_ctx}")
                        if obs_ctx:
                            st.caption(f"Observação: {obs_ctx}")

                        col1, col2 = st.columns(2)
                        with col1:
                            idx_map = {"": 0, "sim": 1, "não": 2}
                            contato_feito = st.selectbox(
                                "Contato realizado?",
                                ["", "sim", "não"],
                                index=idx_map.get(resp_atual, 0),
                            )

                        with col2:
                            responsavel = st.text_input(
                                "Responsável",
                                value=resp_col_val,
                            )

                        resultado = st.text_area(
                            "Resultado",
                            value=res_atual,
                            placeholder="Descreva como foi a conversa e o resultado...",
                        )

                        submitted = st.form_submit_button(
                            "Salvar", width='stretch'
                        )

                        if submitted:
                            if not contato_feito:
                                st.error("Selecione se o contato foi realizado.")
                            else:
                                row_num = find_row_by_id(contatar_sheet, sid)
                                if row_num:
                                    write_cell(contatar_sheet, row_num, "H", contato_feito)
                                    if responsavel.strip():
                                        write_cell(contatar_sheet, row_num, "I", responsavel.strip())
                                    if resultado.strip():
                                        write_cell(contatar_sheet, row_num, "J", resultado.strip())

                                    st.success(f"Contato **{sid}** atualizado!")
                                    st.rerun()
                                else:
                                    st.error(f"ID {sid} não encontrado na aba Contatar.")

# ============================================================
# TAB 2 — TODOS
# ============================================================
with tab2:
    st.subheader("Todos os Contatos da Ação")

    data = get_sheet_data("Contatar")
    if data.empty:
        st.info("Nenhum contato na lista.")
    else:
        st.dataframe(data, width='stretch', hide_index=True)
        st.caption(f"Total: {len(data)} contato(s)")

        if "contato realizado?" in data.columns:
            feitos = (data["contato realizado?"].astype(str).str.lower() == "sim").sum()
            pendentes = len(data) - feitos
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Realizados", int(feitos))
            with col2:
                st.metric("Pendentes", int(pendentes))
            with col3:
                st.metric("Total", len(data))