import streamlit as st
import pandas as pd

def formatar_moeda(valor):
    return f"R$ {float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

# Configuração da Página
st.set_page_config(page_title="Liquidação de Divórcio - Andreolli", page_icon="💔", layout="centered")

# Inicializa o "Carrinho de Compras" na memória do aplicativo
if 'acervo' not in st.session_state:
    st.session_state.acervo = []

st.title("⚖️ Liquidação de Acervo e Partilha")
st.subheader("Andreolli & Souza Advocacia")
st.markdown("*Regime: Comunhão Parcial de Bens (Art. 1.658 CC)*")
st.divider()

# ==========================================
# 1. FORMULÁRIO DE CADASTRO DE BENS E DÍVIDAS
# ==========================================
st.write("### ➕ 1. Adicionar Bem ou Dívida ao Acervo")

with st.form("form_bens", clear_on_submit=True):
    desc = st.text_input("Descrição (Ex: Apartamento Centro, Carro Honda, Dívida Banco):")
    
    col1, col2 = st.columns(2)
    valor = col1.number_input("Valor Atualizado (R$):", min_value=0.0, step=1000.0)
    is_divida = col2.checkbox("Isto é uma DÍVIDA? (Será subtraído do patrimônio)")
    
    natureza = st.selectbox("Natureza Jurídica:", [
        "COMUM (Adquirido onerosamente no casamento)", 
        "PARTICULAR - Pertence ao Cônjuge 1", 
        "PARTICULAR - Pertence ao Cônjuge 2"
    ])
    
    posse = st.radio("Com quem este item ficará APÓS o divórcio?", ["Cônjuge 1", "Cônjuge 2"])
    
    btn_add = st.form_submit_button("📥 Adicionar ao Acervo", type="secondary")
    
    if btn_add and desc and valor > 0:
        # Se for dívida, o valor fica negativo para a matemática bater
        valor_calculo = -valor if is_divida else valor
        
        st.session_state.acervo.append({
            "Descrição": desc,
            "Tipo": "🔴 Dívida" if is_divida else "🟢 Bem",
            "Valor Real": valor_calculo,
            "Natureza": natureza,
            "Ficará com": posse
        })
        st.rerun() # Atualiza a tela

# ==========================================
# 2. EXIBIÇÃO DO CARRINHO (ACERVO)
# ==========================================
st.write("---")
st.write("### 🛒 2. Acervo Cadastrado")

if len(st.session_state.acervo) == 0:
    st.info("Nenhum bem ou dívida cadastrado ainda. Use o formulário acima.")
else:
    # Exibe a tabela de forma bonita
    df = pd.DataFrame(st.session_state.acervo)
    
    # Cria uma cópia visual para mostrar o valor formatado na tabela
    df_visual = df.copy()
    df_visual["Valor"] = df_visual["Valor Real"].apply(formatar_moeda)
    st.dataframe(df_visual[["Descrição", "Tipo", "Valor", "Natureza", "Ficará com"]], use_container_width=True)
    
    if st.button("🗑️ Limpar Todo o Acervo"):
        st.session_state.acervo = []
        st.rerun()

# ==========================================
# 3. MOTOR DE CÁLCULO (ENCONTRO DE CONTAS)
# ==========================================
if len(st.session_state.acervo) > 0:
    st.divider()
    if st.button("🧮 CALCULAR ENCONTRO DE CONTAS (TORNA)", type="primary", use_container_width=True):
        
        # Filtra apenas os bens COMUNS (pois os particulares não entram na meação)
        bens_comuns = [item for item in st.session_state.acervo if "COMUM" in item["Natureza"]]
        bens_particulares = [item for item in st.session_state.acervo if "PARTICULAR" in item["Natureza"]]
        
        # Matemática da Partilha
        patrimonio_liquido_comum = sum(item["Valor Real"] for item in bens_comuns)
        meacao_ideal = patrimonio_liquido_comum / 2
        
        # O que ficou fisicamente com cada um
        ficou_conjuge1 = sum(item["Valor Real"] for item in bens_comuns if item["Ficará com"] == "Cônjuge 1")
        ficou_conjuge2 = sum(item["Valor Real"] for item in bens_comuns if item["Ficará com"] == "Cônjuge 2")
        
        st.header("📋 Relatório de Liquidação")
        
        # Resumo Patrimonial
        st.write("#### 💰 Resumo do Patrimônio Comum (Partilhável)")
        st.info(f"**Patrimônio Líquido Total (Bens - Dívidas):** {formatar_moeda(patrimonio_liquido_comum)}")
        st.success(f"**Meação Ideal (Direito de 50% de cada um):** {formatar_moeda(meacao_ideal)}")
        
        st.write("---")
        
        # Análise da Posse Física
        st.write("#### 📦 Divisão Física dos Bens Comuns")
        colA, colB = st.columns(2)
        colA.metric("Cônjuge 1 reteve:", formatar_moeda(ficou_conjuge1))
        colB.metric("Cônjuge 2 reteve:", formatar_moeda(ficou_conjuge2))
        
        st.write("---")
        
        # Cálculo da Torna (Reposição)
        st.write("#### ⚖️ Encontro de Contas (A Torna)")
        
        if patrimonio_liquido_comum == 0:
            st.warning("O patrimônio comum está zerado (dívidas empatam com os bens). Não há partilha financeira.")
        elif ficou_conjuge1 == meacao_ideal:
            st.success("🎉 **Partilha Perfeita!** O valor físico retido por cada um é exatamente igual à meação. Ninguém deve nada a ninguém.")
        else:
            # Descobre quem reteve mais do que devia
            if ficou_conjuge1 > meacao_ideal:
                devedor = "Cônjuge 1"
                credor = "Cônjuge 2"
                valor_torna = ficou_conjuge1 - meacao_ideal
            else:
                devedor = "Cônjuge 2"
                credor = "Cônjuge 1"
                valor_torna = ficou_conjuge2 - meacao_ideal
                
            st.error(f"🚨 **DESEQUILÍBRIO NA MEAÇÃO:** O {devedor} reteve bens/dívidas cujo valor líquido ultrapassa sua meação legal de 50%.")
            st.warning(f"**SOLUÇÃO JURÍDICA (REPOSIÇÃO):** O **{devedor}** deverá pagar a título de torna o valor de **{formatar_moeda(valor_torna)}** para o **{credor}**.")
            st.caption("Nota: Este pagamento evita o enriquecimento ilícito e iguala o patrimônio financeiro de ambos após o divórcio.")

        # Aviso sobre Bens Particulares
        if len(bens_particulares) > 0:
            st.write("---")
            st.write("#### 🛡️ Bens Particulares (Excluídos da Meação)")
            for bp in bens_particulares:
                st.write(f"- {bp['Descrição']} ({formatar_moeda(bp['Valor Real'])}) -> Pertence exclusivamente ao **{bp['Natureza'].split('-')[1].strip()}**.")