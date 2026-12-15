import streamlit as st

CSS = """
<style>
/* ============================================================
   Hallmark design — earthy minimalist
   Tokens: Furrow paper + Atelier restraint + Hedgerow signal
   ============================================================ */

/* --- Typography --- */
h1, h2, h3, h4 {
    font-family: Georgia, "Times New Roman", serif !important;
    font-weight: 400 !important;
    color: #3D2E1F !important;
    letter-spacing: -0.01em;
    line-height: 1.15;
}
h1 { font-size: 2rem !important; }
h2 { font-size: 1.4rem !important; }
h3 { font-size: 1.15rem !important; }
p, li, label, .stMarkdown {
    color: #5C4A38 !important;
}

/* --- Body background --- */
.stApp, .main, .stMainBlockContainer {
    background-color: #FBF7F0 !important;
}

/* --- Sidebar --- */
[data-testid="stSidebar"] {
    background-color: #F2EBE0 !important;
    border-right: 1px solid #D9CEBC !important;
}
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] p {
    color: #3D2E1F !important;
}
[data-testid="stSidebarNav"] a {
    color: #5C4A38 !important;
    font-family: Georgia, serif !important;
    font-size: 0.95rem;
    border-radius: 6px !important;
    padding: 0.5rem 0.75rem !important;
    margin: 2px 0 !important;
}
[data-testid="stSidebarNav"] a:hover {
    background-color: #E8DDCE !important;
    color: #C06D3F !important;
}
[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: #E8DDCE !important;
    color: #C06D3F !important;
    border-left: 3px solid #C06D3F !important;
}

/* --- Buttons (primary) --- */
.stButton > button, .stFormSubmitButton > button {
    background-color: #C06D3F !important;
    color: #FBF7F0 !important;
    border: 1px solid #A85A30 !important;
    border-radius: 8px !important;
    font-family: Georgia, serif !important;
    font-size: 0.92rem !important;
    font-weight: 400 !important;
    letter-spacing: 0.01em;
    padding: 0.55rem 1.4rem !important;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255, 0.18),
        0 1px 2px rgba(61,46,31, 0.08) !important;
    transition: all 0.15s ease;
    min-height: 44px;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    background-color: #B55938 !important;
    border-color: #9A4829 !important;
    color: #FBF7F0 !important;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255, 0.12),
        0 2px 6px rgba(61,46,31, 0.14) !important;
}
.stButton > button:active, .stFormSubmitButton > button:active {
    transform: translateY(1px);
    box-shadow: inset 0 1px 3px rgba(61,46,31, 0.1) !important;
}

/* --- Secondary buttons --- */
.stButton > button[kind="secondary"], button[kind="secondary"] {
    background-color: #F2EBE0 !important;
    color: #5C4A38 !important;
    border: 1px solid #D9CEBC !important;
    box-shadow: none !important;
}
.stButton > button[kind="secondary"]:hover {
    background-color: #E8DDCE !important;
    border-color: #C06D3F !important;
    color: #C06D3F !important;
}

/* --- Forms --- */
.stForm {
    background-color: #F2EBE0 !important;
    border: 1px solid #E8DDCE !important;
    border-radius: 10px !important;
    padding: 1.5rem !important;
    box-shadow: 0 1px 3px rgba(61,46,31, 0.06) !important;
}

/* --- Text inputs --- */
.stTextInput input, .stTextArea textarea, .stDateInput input {
    background-color: #FBF7F0 !important;
    border: 1px solid #D9CEBC !important;
    border-radius: 6px !important;
    color: #3D2E1F !important;
    font-size: 0.92rem !important;
    padding: 0.5rem 0.7rem !important;
    transition: border-color 0.15s ease;
}
.stTextInput input:focus, .stTextArea textarea:focus, .stDateInput input:focus {
    border-color: #C06D3F !important;
    box-shadow: 0 0 0 2px rgba(192,109,63, 0.15) !important;
    outline: none !important;
}

/* --- Select boxes / dropdowns --- */
.stSelectbox > div > div {
    background-color: #FBF7F0 !important;
    border: 1px solid #D9CEBC !important;
    border-radius: 6px !important;
}

/* --- Tables / dataframes --- */
[data-testid="stDataFrame"] {
    border: 1px solid #D9CEBC !important;
    border-radius: 8px !important;
    overflow: hidden;
}
[data-testid="stDataFrame"] th {
    background-color: #F2EBE0 !important;
    color: #3D2E1F !important;
    font-family: Georgia, serif !important;
    font-weight: 400 !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.02em;
    border-bottom: 2px solid #D9CEBC !important;
    padding: 0.6rem 0.8rem !important;
}
[data-testid="stDataFrame"] td {
    color: #5C4A38 !important;
    border-bottom: 1px solid #E8DDCE !important;
    padding: 0.4rem 0.8rem !important;
}
[data-testid="stDataFrame"] tr:hover td {
    background-color: #F5F0E8 !important;
}

/* --- Tabs --- */
.stTabs [data-baseweb="tab-list"] {
    gap: 0 !important;
    border-bottom: 2px solid #D9CEBC !important;
    background-color: transparent !important;
}
.stTabs [data-baseweb="tab"] {
    font-family: Georgia, serif !important;
    font-size: 0.92rem !important;
    color: #5C4A38 !important;
    background-color: transparent !important;
    border-radius: 6px 6px 0 0 !important;
    padding: 0.5rem 1rem !important;
    margin-right: 2px;
    border: 1px solid transparent !important;
    border-bottom: none !important;
}
.stTabs [data-baseweb="tab"]:hover {
    color: #C06D3F !important;
    background-color: #F2EBE0 !important;
}
.stTabs [aria-selected="true"] {
    color: #C06D3F !important;
    background-color: #F2EBE0 !important;
    border-color: #D9CEBC !important;
    border-bottom: 2px solid #C06D3F !important;
}

/* --- Dividers --- */
hr, .stDivider {
    border-color: #D9CEBC !important;
}

/* --- Success / info / error messages --- */
.stSuccess {
    background-color: #EDF3E8 !important;
    border: 1px solid #6B8E5A !important;
    color: #4A6A3A !important;
    border-radius: 6px !important;
}
.stError {
    background-color: #FCF0EE !important;
    border: 1px solid #C06D3F !important;
    color: #8B3A1F !important;
    border-radius: 6px !important;
}
.stInfo {
    background-color: #F2EBE0 !important;
    border: 1px solid #D9CEBC !important;
    color: #5C4A38 !important;
    border-radius: 6px !important;
}

/* --- Captions --- */
.stCaption {
    color: #8B7A66 !important;
    font-size: 0.82rem !important;
}

/* --- Expanders --- */
.streamlit-expanderHeader {
    font-family: Georgia, serif !important;
    color: #3D2E1F !important;
}

/* --- Navigation (page links in sidebar) --- */
[data-testid="stSidebarNavLink"] {
    transition: all 0.12s ease;
}

/* --- Metric cards --- */
[data-testid="stMetricValue"] {
    color: #C06D3F !important;
}
</style>
"""


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)
