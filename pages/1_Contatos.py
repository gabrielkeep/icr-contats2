import datetime

import streamlit as st

from auth import check_password
from sheets import (
    add_days,
    connect,
    escape_formula,
    find_next_row,
    find_row_by_id,
    gerar_id_safe,
    get_dropdown_options,
    get_sheet_data,
    write_cell,
)
from utils import (
    CONTATOS_COLS,
    CONTATOS_REQUIRED,
    ORIGEM_CONTATO,
    REGIAO,
    SIM_NAO,
    parse_option,
)

from style import apply_style

st.set_page_config(page_title="Contatos", page_icon="📋")

apply_style()

if not check_password():
    st.stop()

spreadsheet = connect()
sheet = spreadsheet.worksheet("Contatos")

tab1, tab2, tab3 = st.tabs(["Novo Contato", "Listar Contatos", "Editar Contato"])

# ============================================================
# TAB 1 — NOVO CONTATO
# ============================================================
with tab1:
    st.subheader("Cadastrar Novo Contato")

    with st.form("form_novo_contato", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            nome = st.text_input("Nome *")
            telefone = st.text_input("Telefone *")
            nascimento = st.date_input(
                "Data de Nascimento *",
                format="DD/MM/YYYY",
                min_value=datetime.date(1900, 1, 1),
            )
            bairro = st.text_input("Bairro")
            cidade = st.text_input("Cidade")

        with col2:
            regiao = st.selectbox("Região", [""] + REGIAO)
            origem = st.selectbox("Origem do Contato", [""] + ORIGEM_CONTATO)
            dt_entrada = st.date_input(
                "Data de Entrada",
                value=datetime.date.today(),
                format="DD/MM/YYYY",
            )
            no_grupo = st.selectbox("Está no grupo?", [""] + SIM_NAO)
            profissao = st.text_input("Profissão / Formação")

        militante_opts = get_dropdown_options("Secretaria")
        id_militante = st.selectbox(
            "Militante Responsável",
            [""] + militante_opts,
        )

        observacao = st.text_area("Observação")

        submitted = st.form_submit_button("Salvar Contato", width='stretch')

        if submitted:
            erros = []
            if not nome.strip():
                erros.append("Nome")
            if not telefone.strip():
                erros.append("Telefone")
            if not nascimento:
                erros.append("Data de Nascimento")

            if erros:
                st.error(
                    f"Campos obrigatórios não preenchidos: {', '.join(erros)}"
                )
            else:
                novo_id = gerar_id_safe(sheet, "C")
                next_row = find_next_row(sheet)

                valores = {
                    "id": novo_id,
                    "nome": escape_formula(nome.strip()),
                    "telefone": "'" + telefone.strip(),
                    "nascimento": nascimento.strftime("%d/%m/%Y"),
                    "bairro": escape_formula(bairro.strip()),
                    "regiao": regiao,
                    "cidade": escape_formula(cidade.strip()),
                    "profissao_formacao": escape_formula(profissao.strip()),
                    "origem_contato": origem,
                    "observacao": escape_formula(observacao.strip()),
                    "dt_entrada": dt_entrada.strftime("%d/%m/%Y"),
                    "id_militante": parse_option(id_militante),
                    "no_grupo": no_grupo,
                }

                for campo, valor in valores.items():
                    col_letra = CONTATOS_COLS[campo]
                    write_cell(sheet, next_row, col_letra, valor)

                dt_indicada = add_days(dt_entrada.strftime("%d/%m/%Y"), 15)
                if dt_indicada:
                    write_cell(sheet, next_row, "M", dt_indicada)

                st.success(f"Contato **{novo_id}** cadastrado com sucesso!")
                st.rerun()

# ============================================================
# TAB 2 — LISTAR CONTATOS
# ============================================================
with tab2:
    st.subheader("Buscar Contatos")

    search = st.text_input(
        "Filtrar por nome",
        key="search_contatos",
        placeholder="Digite parte do nome...",
    )

    data = get_sheet_data("Contatos")

    if not data.empty:
        nome_col = data.columns[1] if len(data.columns) > 1 else data.columns[0]
        if search:
            data = data[
                data[nome_col].str.contains(search, case=False, na=False)
            ]

        if data.empty:
            st.info("Nenhum contato encontrado com esse filtro.")
        else:
            # Mostra apenas colunas relevantes para visualização
            colunas_visiveis = [
                c
                for c in data.columns
                if c
                not in [
                    "dt_ultimo_contato",
                    "dt_indicada_contato",
                    "dt_ultima_celula",
                ]
            ]
            df_view = data[colunas_visiveis] if colunas_visiveis else data
            st.dataframe(df_view, width='stretch', hide_index=True)
            st.caption(f"Total: {len(df_view)} contato(s)")
    else:
        st.info("Nenhum contato cadastrado ainda.")

# ============================================================
# TAB 3 — EDITAR CONTATO
# ============================================================
with tab3:
    st.subheader("Editar Contato")

    data = get_sheet_data("Contatos")

    if data.empty:
        st.info("Nenhum contato cadastrado ainda.")
    else:
        id_col = data.columns[0]
        nome_col = data.columns[1] if len(data.columns) > 1 else data.columns[0]

        valid = data[id_col].notna() & (data[id_col] != "")
        data = data[valid]

        if data.empty:
            st.info("Nenhum contato cadastrado ainda.")
        else:
            options = [f"{r[id_col]} - {r[nome_col]}" for _, r in data.iterrows()]
            selected = st.selectbox(
                "Selecionar Contato para Editar",
                [""] + options,
                key="edit_contato_select",
            )

            if selected:
                selected_id = parse_option(selected)
                row_idx = data[data[id_col] == selected_id].index[0]
                row_data = data.loc[row_idx]
                row_num = find_row_by_id(sheet, selected_id)

                if row_num is None:
                    st.error("Contato não encontrado na planilha.")
                else:
                    with st.form("form_editar_contato"):
                        col1, col2 = st.columns(2)

                        with col1:
                            # Coluna B (índice 1) = nome
                            edit_nome = st.text_input(
                                "Nome *",
                                value=row_data.iloc[1] if row_data.iloc[1] else "",
                            )
                            # Coluna C (índice 2) = telefone
                            edit_telefone = st.text_input(
                                "Telefone *",
                                value=row_data.iloc[2] if row_data.iloc[2] else "",
                            )
                            # Coluna D (índice 3) = nascimento
                            nasc_val = row_data.iloc[3] if row_data.iloc[3] else None
                            edit_nascimento = st.text_input(
                                "Data de Nascimento * (DD/MM/AAAA)",
                                value=str(nasc_val) if nasc_val else "",
                            )
                            # Coluna E (índice 4) = bairro
                            edit_bairro = st.text_input(
                                "Bairro",
                                value=row_data.iloc[4] if row_data.iloc[4] else "",
                            )
                            # Coluna F (índice 5) = regiao
                            regiao_atual = row_data.iloc[5] if row_data.iloc[5] else ""
                            if regiao_atual not in REGIAO:
                                regiao_atual = ""
                            edit_regiao = st.selectbox(
                                "Região",
                                [""] + REGIAO,
                                index=([""] + REGIAO).index(regiao_atual)
                                if regiao_atual in REGIAO
                                else 0,
                            )
                            # Coluna G (índice 6) = cidade
                            edit_cidade = st.text_input(
                                "Cidade",
                                value=row_data.iloc[6] if row_data.iloc[6] else "",
                            )

                        with col2:
                            # Coluna H (índice 7) = profissao_formacao
                            edit_profissao = st.text_input(
                                "Profissão / Formação",
                                value=row_data.iloc[7] if row_data.iloc[7] else "",
                            )
                            # Coluna I (índice 8) = origem_contato
                            origem_atual = (
                                row_data.iloc[8] if row_data.iloc[8] else ""
                            )
                            if origem_atual not in ORIGEM_CONTATO:
                                origem_atual = ""
                            edit_origem = st.selectbox(
                                "Origem do Contato",
                                [""] + ORIGEM_CONTATO,
                                index=([""] + ORIGEM_CONTATO).index(origem_atual)
                                if origem_atual in ORIGEM_CONTATO
                                else 0,
                            )
                            # Coluna J (índice 9) = observacao
                            edit_observacao = st.text_area(
                                "Observação",
                                value=row_data.iloc[9] if row_data.iloc[9] else "",
                            )
                            # Coluna K (índice 10) = dt_entrada
                            dt_entrada_val = (
                                row_data.iloc[10] if row_data.iloc[10] else ""
                            )
                            edit_dt_entrada = st.text_input(
                                "Data de Entrada (DD/MM/AAAA)",
                                value=str(dt_entrada_val) if dt_entrada_val else "",
                            )
                            # Coluna O (índice 14) = id_militante
                            militante_opts = get_dropdown_options("Secretaria")
                            mid_atual = (
                                row_data.iloc[14] if len(row_data) > 14 else ""
                            )
                            mid_current = ""
                            if mid_atual and militante_opts:
                                for m in militante_opts:
                                    if m.startswith(str(mid_atual)):
                                        mid_current = m
                                        break
                            edit_id_militante = st.selectbox(
                                "Militante Responsável",
                                [""] + militante_opts,
                                index=([""] + militante_opts).index(mid_current)
                                if mid_current in militante_opts
                                else 0,
                            )
                            # Coluna P (índice 15) = no_grupo
                            grupo_atual = (
                                row_data.iloc[15] if len(row_data) > 15 else ""
                            )
                            if grupo_atual not in SIM_NAO:
                                grupo_atual = ""
                            edit_no_grupo = st.selectbox(
                                "Está no grupo?",
                                [""] + SIM_NAO,
                                index=([""] + SIM_NAO).index(grupo_atual)
                                if grupo_atual in SIM_NAO
                                else 0,
                            )

                        submitted_edit = st.form_submit_button(
                            "Salvar Alterações", width='stretch'
                        )

                        if submitted_edit:
                            erros = []
                            if not edit_nome.strip():
                                erros.append("Nome")
                            if not edit_telefone.strip():
                                erros.append("Telefone")
                            if not edit_nascimento.strip():
                                erros.append("Data de Nascimento")

                            if erros:
                                st.error(
                                    f"Campos obrigatórios: {', '.join(erros)}"
                                )
                            else:
                                updates = {
                                    "nome": escape_formula(edit_nome.strip()),
                                    "telefone": "'" + edit_telefone.strip(),
                                    "nascimento": edit_nascimento.strip(),
                                    "bairro": escape_formula(edit_bairro.strip()),
                                    "regiao": edit_regiao,
                                    "cidade": escape_formula(edit_cidade.strip()),
                                    "profissao_formacao": escape_formula(edit_profissao.strip()),
                                    "origem_contato": edit_origem,
                                    "observacao": escape_formula(edit_observacao.strip()),
                                    "dt_entrada": edit_dt_entrada.strip(),
                                    "id_militante": parse_option(edit_id_militante),
                                    "no_grupo": edit_no_grupo,
                                }

                                for campo, valor in updates.items():
                                    col_letra = CONTATOS_COLS[campo]
                                    write_cell(sheet, row_num, col_letra, valor)

                                if edit_dt_entrada.strip():
                                    dt_indicada = add_days(edit_dt_entrada.strip(), 15)
                                    write_cell(sheet, row_num, "M", dt_indicada)

                                st.success(
                                    f"Contato **{selected_id}** atualizado!"
                                )
                                st.rerun()
