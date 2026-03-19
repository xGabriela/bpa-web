import streamlit as st
import csv
import os

# ==============================
# CONFIG
# ==============================
LAYOUT = {
    "tipo_registro": (0, 1),
    "ibge": (75, 80),
    "cep": (191, 198),
    "logradouro": (199, 201),
    "endereco": (202, 231)
}

MUNICIPIOS = {
    "GUACUI": ("29560000", "320230"),
    "IRUPI": ("29398000", "320265"),
    "IUNA": ("29390000", "320300"),
    "ALEGRE": ("29500000", "320020"),
    "APIACA": ("29450001", "320050"),
    "IBITIRAMA": ("29540000", "320255"),
    "MUNIZ FREIRE": ("29380000", "320370"),
}

CEP_GUACUI = "29560000"
IBGE_GUACUI = "320230"

# ==============================
# FUNÇÕES
# ==============================
def extrair(linha, ini, fim):
    return linha[ini:fim+1]

def substituir(linha, ini, fim, valor):
    tam = fim - ini + 1
    valor = valor.ljust(tam)[:tam]
    return linha[:ini] + valor + linha[fim+1:]

def carregar_cep_ibge():
    mapa = {}
    caminho = os.path.join(os.getcwd(), "cep_ibge.csv")

    with open(caminho, newline='', encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cep = row["cep"].replace("-", "").replace(".", "").strip()
            mapa[cep] = row["ibge"].strip()[:6]

    return mapa

# ==============================
# INTERFACE
# ==============================
st.title("Processador BPA - Rede Cuidar")

arquivo = st.file_uploader("Envie o arquivo BPA (PA*)")

if arquivo:
    nome_original = arquivo.name 

    if not nome_original.upper().startswith("PA"):
        st.error("Arquivo inválido! Deve começar com 'PA'.")
        st.stop()

    linhas = arquivo.read().decode("latin-1").splitlines(True)
    cep_ibge = carregar_cep_ibge()
    
    saida = []
    total_registros = 0
    linhas_alteradas = 0

    for i, linha in enumerate(linhas):

        # Ignorar cabeçalho
        if i == 0:
            saida.append(linha)
            continue

        linha_original = linha  

        if extrair(linha, *LAYOUT["tipo_registro"]) == "03":
            total_registros += 1
            
            cep = extrair(linha, *LAYOUT["cep"]).strip()
            ibge = extrair(linha, *LAYOUT["ibge"]).strip()
            logradouro = extrair(linha, *LAYOUT["logradouro"]).strip()
            endereco = extrair(linha, *LAYOUT["endereco"]).upper()

            cep_limpo = cep.replace("-", "").replace(".", "").strip()
            municipio_aplicado = False

            # APIACÁ
            if cep_limpo == "29450000":
                linha = substituir(linha, *LAYOUT["cep"], "29450001")
                linha = substituir(linha, *LAYOUT["ibge"], "320050")
                municipio_aplicado = True

            # Logradouro inválido
            if logradouro == "" or logradouro == "000":
                linha = substituir(linha, *LAYOUT["logradouro"], "081")

            # Caso "C"
            if endereco.strip() == "C":
                linha = substituir(linha, *LAYOUT["cep"], CEP_GUACUI)
                linha = substituir(linha, *LAYOUT["ibge"], IBGE_GUACUI)
                municipio_aplicado = True

            # Município pelo nome
            if not municipio_aplicado:
                for nome, (cep_fix, ibge_fix) in MUNICIPIOS.items():
                    if nome in endereco:
                        linha = substituir(linha, *LAYOUT["cep"], cep_fix)
                        linha = substituir(linha, *LAYOUT["ibge"], ibge_fix)
                        municipio_aplicado = True
                        break

            # CEP → IBGE (agora mais robusto)
            if not municipio_aplicado:
                if cep_limpo in cep_ibge:
                    linha = substituir(linha, *LAYOUT["ibge"], cep_ibge[cep_limpo])

        if linha != linha_original:
            linhas_alteradas += 1

        saida.append(linha)

    resultado = "".join(saida)

    st.success("Arquivo processado com sucesso!")
    st.info(f"Total de registros: {total_registros}")
    st.info(f"Linhas alteradas: {linhas_alteradas}")

    percentual = (linhas_alteradas / total_registros * 100) if total_registros else 0
    st.info(f"Percentual de alteração: {percentual:.2f}%")

    nome_base = os.path.splitext(nome_original)[0]
    nome_saida = f"{nome_base}_editado.txt"

    st.download_button(
        label="Baixar arquivo tratado",
        data=resultado,
        file_name=nome_saida
    )