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

st.set_page_config(page_title="Militantes / Secretarias", page_icon="👤")

apply_style()

if not check_password():
    st.stop()

spreadsheet = connect()
sec_sheet = spreadsheet.worksheet("Secretaria")

tab1, tab2, tab3 = st.tabs(
    ["Nova Secretaria", "Listar Militantes", "Editar Militante"]
)

# ============================================================
# TAB 1 — NOVA SECRETARIA (MILITANTE)
# ============================================================
with tab1:
    st.subheader("Cadastrar Militante / Secretaria")
    st.caption(
        "Cada militante é vinculado a uma secretaria. O ID (M001, M002...) "
        "é gerado automaticamente."
    )

    with st.form("form_nova_secretaria", clear_on_submit=True):
        secretaria = st.selectbox("Secretaria *", [""] + SECRETARIA)

        submitted = st.form_submit_button(
            "Salvar Militante", width='stretch'
        )

        if submitted:
            if not secretaria:
                st.error("Selecione uma secretaria.")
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
                    secretaria,
                )

                st.success(
                    f"Militante **{novo_id}** cadastrado na **{secretaria}**!"
                )
                st.rerun()

# ============================================================
# TAB 2 — LISTAR MILITANTES
# ============================================================
with tab2:
    st.subheader("Militantes Cadastrados")

    sec_data = get_sheet_data("Secretaria")

    if sec_data.empty:
        st.info("Nenhum militante cadastrado.")
    else:
        id_col = sec_data.columns[0]
        sec_col = sec_data.columns[1] if len(sec_data.columns) > 1 else None

        valid = sec_data[id_col].notna() & (sec_data[id_col] != "")
        sec_data = sec_data[valid]

        if sec_data.empty:
            st.info("Nenhum militante cadastrado.")
        else:
            st.dataframe(sec_data, width='stretch', hide_index=True)
            st.caption(f"Total: {len(sec_data)} militante(s)")

# ============================================================
# TAB 3 — EDITAR MILITANTE
# ============================================================
with tab3:
    st.subheader("Editar Militante")

    sec_data = get_sheet_data("Secretaria")

    if sec_data.empty:
        st.info("Nenhum militante cadastrado.")
    else:
        id_col = sec_data.columns[0]
        sec_col = sec_data.columns[1] if len(sec_data.columns) > 1 else id_col

        valid = sec_data[id_col].notna() & (sec_data[id_col] != "")
        sec_data = sec_data[valid]

        if sec_data.empty:
            st.info("Nenhum militante cadastrado.")
        else:
            options = [
                f"{r[id_col]} - {r[sec_col]}" for _, r in sec_data.iterrows()
            ]
            selected = st.selectbox(
                "Selecionar Militante",
                [""] + options,
                key="edit_militante_select",
            )

            if selected:
                selected_id = parse_option(selected)

                mil_row = sec_data[sec_data[id_col] == selected_id]
                secretaria_atual = (
                    mil_row.iloc[0][sec_col]
                    if not mil_row.empty and sec_col
                    else ""
                )

                with st.form("form_editar_militante"):
                    sec_index = 0
                    if secretaria_atual and secretaria_atual in SECRETARIA:
                        sec_index = ([""] + SECRETARIA).index(secretaria_atual)
                    else:
                        # Valor atual fora da lista padrão: inclui dinamicamente
                        opcoes = [""] + list(SECRETARIA)
                        if secretaria_atual and secretaria_atual not in opcoes:
                            opcoes.append(secretaria_atual)
                        sec_index = opcoes.index(secretaria_atual) if secretaria_atual else 0

                    edit_secretaria = st.selectbox(
                        "Secretaria",
                        [""] + SECRETARIA,
                        index=sec_index,
                    )

                    submitted_edit = st.form_submit_button(
                        "Salvar Alterações", width='stretch'
                    )

                    if submitted_edit:
                        if not edit_secretaria:
                            st.error("Selecione uma secretaria.")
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
                                f"Militante **{selected_id}** atualizado!"
                            )
                            st.rerun()