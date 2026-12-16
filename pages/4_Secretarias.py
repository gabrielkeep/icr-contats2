import streamlit as st

from auth import check_password
from sheets import (
    connect,
    find_next_row,
    find_row_by_id,
    gerar_id_safe,
    get_sheet_data,
    write_cell,
)
from utils import (
    SECRETARIA,
    SECRETARIA_COLS,
    parse_option,
)
from style import apply_style

st.set_page_config(page_title="Secretarias", page_icon="🏛️")

apply_style()

if not check_password():
    st.stop()

spreadsheet = connect()
sec_sheet = spreadsheet.worksheet("Secretaria")

tab1, tab2, tab3 = st.tabs(
    ["Nova Secretaria", "Listar Secretarias", "Editar Secretaria"]
)

# ============================================================
# TAB 1 — NOVA SECRETARIA
# ============================================================
with tab1:
    st.subheader("Cadastrar Secretaria")
    st.caption(
        "Cada secretaria recebe um ID automático (M001, M002...). "
        "Os contatos são vinculados a uma secretaria no cadastro."
    )

    with st.form("form_nova_secretaria", clear_on_submit=True):
        nome_secretaria = st.selectbox("Nome da Secretaria *", [""] + SECRETARIA)

        submitted = st.form_submit_button(
            "Salvar Secretaria", width='stretch'
        )

        if submitted:
            if not nome_secretaria:
                st.error("Selecione o nome da secretaria.")
            else:
                novo_id = gerar_id_safe(sec_sheet, "M")
                next_row = find_next_row(sec_sheet)

                write_cell(
                    sec_sheet,
                    next_row,
                    SECRETARIA_COLS["id_militante"],
                    novo_id,
                )
                write_cell(
                    sec_sheet,
                    next_row,
                    SECRETARIA_COLS["secretaria"],
                    nome_secretaria,
                )

                st.success(f"Secretaria **{novo_id}** — **{nome_secretaria}** cadastrada!")
                st.rerun()

# ============================================================
# TAB 2 — LISTAR SECRETARIAS
# ============================================================
with tab2:
    st.subheader("Secretarias Cadastradas")

    sec_data = get_sheet_data("Secretaria")

    if sec_data.empty:
        st.info("Nenhuma secretaria cadastrada.")
    else:
        id_col = sec_data.columns[0]
        sec_col = sec_data.columns[1] if len(sec_data.columns) > 1 else None

        valid = sec_data[id_col].notna() & (sec_data[id_col] != "")
        sec_data = sec_data[valid]

        if sec_data.empty:
            st.info("Nenhuma secretaria cadastrada.")
        else:
            st.dataframe(sec_data, width='stretch', hide_index=True)
            st.caption(f"Total: {len(sec_data)} secretaria(s)")

# ============================================================
# TAB 3 — EDITAR SECRETARIA
# ============================================================
with tab3:
    st.subheader("Editar Secretaria")

    sec_data = get_sheet_data("Secretaria")

    if sec_data.empty:
        st.info("Nenhuma secretaria cadastrada.")
    else:
        id_col = sec_data.columns[0]
        sec_col = sec_data.columns[1] if len(sec_data.columns) > 1 else id_col

        valid = sec_data[id_col].notna() & (sec_data[id_col] != "")
        sec_data = sec_data[valid]

        if sec_data.empty:
            st.info("Nenhuma secretaria cadastrada.")
        else:
            options = [
                f"{r[id_col]} - {r[sec_col]}" for _, r in sec_data.iterrows()
            ]
            selected = st.selectbox(
                "Selecionar Secretaria",
                [""] + options,
                key="edit_secretaria_select",
            )

            if selected:
                selected_id = parse_option(selected)

                sec_row = sec_data[sec_data[id_col] == selected_id]
                secretaria_atual = (
                    sec_row.iloc[0][sec_col]
                    if not sec_row.empty and sec_col
                    else ""
                )

                with st.form("form_editar_secretaria"):
                    sec_index = 0
                    if secretaria_atual and secretaria_atual in SECRETARIA:
                        sec_index = ([""] + SECRETARIA).index(secretaria_atual)
                    else:
                        opcoes = [""] + list(SECRETARIA)
                        if secretaria_atual and secretaria_atual not in opcoes:
                            opcoes.append(secretaria_atual)
                        sec_index = opcoes.index(secretaria_atual) if secretaria_atual else 0

                    edit_secretaria = st.selectbox(
                        "Nome da Secretaria",
                        [""] + SECRETARIA,
                        index=sec_index,
                    )

                    submitted_edit = st.form_submit_button(
                        "Salvar Alterações", width='stretch'
                    )

                    if submitted_edit:
                        if not edit_secretaria:
                            st.error("Selecione o nome da secretaria.")
                        else:
                            sec_row_num = find_row_by_id(
                                sec_sheet, selected_id
                            )

                            if sec_row_num:
                                write_cell(
                                    sec_sheet,
                                    sec_row_num,
                                    SECRETARIA_COLS["secretaria"],
                                    edit_secretaria,
                                )

                            st.success(
                                f"Secretaria **{selected_id}** atualizada!"
                            )
                            st.rerun()