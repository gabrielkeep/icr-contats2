from datetime import datetime, timedelta

import pandas as pd
import streamlit as st
from google.oauth2.service_account import Credentials
import gspread

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
]


def connect():
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=SCOPES,
    )
    client = gspread.authorize(creds)
    return client.open_by_key(st.secrets["SPREADSHEET_ID"])


def get_sheet_data(sheet_name: str) -> pd.DataFrame:
    spreadsheet = connect()
    sheet = spreadsheet.worksheet(sheet_name)
    data = sheet.get_all_values()
    if len(data) <= 1:
        return pd.DataFrame()
    headers = data[0]
    rows = data[1:]
    return pd.DataFrame(rows, columns=headers)


def gerar_id(sheet, prefixo: str) -> str:
    col_a = sheet.col_values(1)[1:]
    max_num = 0
    for val in col_a:
        if val and val.startswith(prefixo):
            num_part = val[len(prefixo) :]
            if num_part.isdigit():
                max_num = max(max_num, int(num_part))
    return f"{prefixo}{str(max_num + 1).zfill(3)}"


def find_next_row(sheet) -> int:
    col_a = sheet.col_values(1)
    for i in range(len(col_a) - 1, 0, -1):
        if col_a[i].strip():
            return i + 2
    return 2


def find_row_by_id(sheet, id_value: str) -> int | None:
    col_a = sheet.col_values(1)
    for i, val in enumerate(col_a):
        if val == id_value:
            return i + 1
    return None


def escape_formula(value: str) -> str:
    if not value:
        return value
    if value[0] in ("=", "+", "-", "@"):
        return "'" + value
    return value


def gerar_id_safe(sheet, prefixo: str, max_tentativas: int = 10) -> str:
    for _ in range(max_tentativas):
        novo_id = gerar_id(sheet, prefixo)
        if find_row_by_id(sheet, novo_id) is None:
            return novo_id
    raise RuntimeError(
        f"Não foi possível gerar ID único para prefixo {prefixo}"
    )


def write_cell(sheet, row: int, col_letter: str, value):
    if value:
        sheet.update(
            f"{col_letter}{row}",
            [[value]],
            value_input_option="USER_ENTERED",
        )


def get_dropdown_options(sheet_name: str) -> list[str]:
    """Retorna lista de opções formatadas 'ID - Nome' para dropdowns."""
    df = get_sheet_data(sheet_name)
    if df.empty or len(df.columns) < 2:
        return []

    id_col = df.columns[0]
    nome_col = df.columns[1]
    valid = df[id_col].notna() & (df[id_col] != "")
    df = df[valid]

    return [f"{r[id_col]} - {r[nome_col]}" for _, r in df.iterrows()]


def lookup_nome_contato(spreadsheet, id_contato: str) -> str:
    if not id_contato:
        return ""
    contatos = spreadsheet.worksheet("Contatos")
    ids = contatos.col_values(1)
    nomes = contatos.col_values(2)
    for i, cid in enumerate(ids):
        if cid == id_contato and i < len(nomes):
            return nomes[i]
    return ""


def add_days(date_str: str, days: int) -> str:
    if not date_str:
        return ""
    try:
        dt = datetime.strptime(date_str, "%d/%m/%Y")
        return (dt + timedelta(days=days)).strftime("%d/%m/%Y")
    except ValueError:
        return ""


def update_contato_cell(spreadsheet, id_contato: str, col_letter: str, value):
    if not id_contato or not value:
        return
    contatos = spreadsheet.worksheet("Contatos")
    row = find_row_by_id(contatos, id_contato)
    if row:
        contatos.update(
            f"{col_letter}{row}",
            [[value]],
            value_input_option="USER_ENTERED",
        )
