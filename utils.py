# ============================================================
# Opções de listas suspensas (dropdowns)
# ============================================================

ORIGEM_CONTATO = [
    "Panfletagem",
    "Ato",
    "Indicação",
    "Redes Sociais",
    "Faculdade/Escola",
    "Outro",
]

REGIAO = [
    "Centro",
    "Zona Leste",
    "Zona Oeste",
    "Zona Norte",
    "Zona Sul",
    "Outra",
]

SIM_NAO = ["Sim", "Não"]

TIPO_ATIVIDADE = [
    "Reunião de Célula",
    "Formação",
    "Ato/Panfletagem",
    "Plenária",
]

STATUS_FREQUENCIA = [
    "Presente",
    "Justificado",
    "Ausente",
]

CANAL = [
    "WhatsApp",
    "Ligação",
    "Presencial",
    "Instagram",
]

RESULTADO = [
    "Respondeu - Interesse",
    "Respondeu - Sem tempo agora",
    "Visualizou sem resposta",
    "Número inválido",
]

SECRETARIA = [
    "Secretaria de Organização",
    "Secretaria de Contatos",
    "Secretaria de Coleta",
    "Secretaria de Formação",
    "Secretaria de Imprensa",
]


# ============================================================
# Mapeamento de colunas (letra da coluna na planilha)
# Ajuste aqui se a ordem das colunas na sua planilha for diferente
# ============================================================

# Colunas L, M, N são fórmulas (dt_ultimo_contato, dt_indicada_contato, dt_ultima_celula)
# — NÃO escrevemos nelas, por isso não aparecem neste mapeamento.
CONTATOS_COLS = {
    "id":                   "A",
    "nome":                 "B",
    "telefone":             "C",
    "nascimento":           "D",
    "bairro":               "E",
    "regiao":               "F",
    "cidade":               "G",
    "profissao_formacao":   "H",
    "origem_contato":       "I",
    "observacao":           "J",
    "dt_entrada":           "K",
    "id_militante":         "O",
    "no_grupo":             "P",
}

# Colunas que NUNCA devem ser escritas (fórmulas automáticas)
CONTATOS_FORMULA = [
    "dt_ultimo_contato",
    "dt_indicada_contato",
    "dt_ultima_celula",
]

CONTATOS_REQUIRED = ["nome", "telefone", "nascimento"]

FREQUENCIA_COLS = {
    "id_frequencia":        "A",
    "data_reuniao":         "B",
    "tipo_atividade":       "C",
    "id_contato":           "D",
    "status":               "F",
    "observacao_reuniao":   "G",
}

# Coluna E (nome_contato) é fórmula — NUNCA escrever nela
FREQUENCIA_FORMULA_COLS = [5]  # coluna E

FREQUENCIA_REQUIRED = ["data_reuniao", "id_contato"]

HISTORICO_COLS = {
    "id_interacao":     "A",
    "data_contato":     "B",
    "id_contato":       "C",
    "id_militante":     "E",
    "canal":            "F",
    "resultado":        "G",
    "resumo_conversa":  "H",
}

# Coluna D (nome_contato) é fórmula — NUNCA escrever nela
HISTORICO_FORMULA_COLS = [4]  # coluna D

HISTORICO_REQUIRED = ["data_contato", "id_contato"]

SECRETARIA_COLS = {
    "id_militante": "A",
    "secretaria":   "B",
}


# ============================================================
# Helpers
# ============================================================

def col_letter_to_index(letter: str) -> int:
    return ord(letter.upper()) - ord("A")


def parse_option(option: str) -> str:
    """Extrai o ID de uma string no formato 'C001 - João Silva'."""
    if not option or " - " not in option:
        return ""
    return option.split(" - ")[0]
