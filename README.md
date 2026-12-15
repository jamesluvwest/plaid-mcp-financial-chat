# 💬 Chat Financeiro — Plaid Sandbox & MCP

Aplicativo web interativo desenvolvido em **Python** e **Streamlit** que simula um assistente financeiro inteligente. O projeto conecta-se ao ambiente de testes (**Plaid Sandbox**) e utiliza servidores **MCP (Model Context Protocol)** para consultar saldos bancários e históricos de transações fictícias em linguagem natural.

> ⚠️ **Aviso:** Esta aplicação utiliza exclusivamente dados fictícios do ambiente **Plaid Sandbox** para fins de demonstração e portfólio. Nenhuma informação bancária real é acessada ou armazenada.

---

## ✨ Funcionalidades

- **Consulta de Saldos em Tempo Real:** Exibe saldos atuais e disponíveis de diferentes tipos de contas (conta corrente, poupança, cartão de crédito, investimentos).
- **Histórico de Gastos:** Lista transações recentes com data, valor e estabelecimento.
- **Interface Conversacional:** Chat intuitivo construído com Streamlit para perguntas em linguagem natural.
- **Arquitetura Segura:** Gerenciamento de credenciais via variáveis de ambiente (`.env`), garantindo que chaves de API nunca sejam expostas no código-fonte.
- **Integração MCP:** Suporte configurado via `.mcp.json` para ferramentas financeiras (Plaid e Pluggy).

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.10+**
- **Streamlit** (Interface Web)
- **Plaid API (Sandbox)** (Dados financeiros simulados)
- **Python-dotenv** (Gestão de variáveis de ambiente)
- **MCP (Model Context Protocol)** (Integração de ferramentas para agentes)

---

## 🚀 Como Executar o Projeto

### 1. Clone o repositório
```bash
git clone https://github.com/jamesluvwest/plaid-mcp-financial-chat.git
cd plaid-mcp-financial-chat
```

### 2. Crie e ative um ambiente virtual
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# ou
.venv\Scripts\activate     # Windows
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente
Crie um arquivo `.env` na raiz do projeto (este arquivo é ignorado pelo Git) e adicione suas credenciais de teste da Plaid:
```env
PLAID_CLIENT_ID=seu_client_id_aqui
PLAID_SECRET=sua_chave_secret_sandbox_aqui
PLAID_ENV=sandbox
```

### 5. Execute a aplicação
```bash
streamlit run app.py
```
O aplicativo estará disponível no navegador em `http://localhost:8501`.

---

## 📂 Estrutura do Projeto

```text
├── app.py              # Código principal da aplicação Streamlit
├── .mcp.json           # Configuração dos servidores MCP (Plaid e Pluggy)
├── requirements.txt    # Dependências do projeto Python
├── .gitignore          # Arquivos e pastas ignorados pelo Git (.env, .venv, etc.)
└── README.md           # Documentação do projeto
```
