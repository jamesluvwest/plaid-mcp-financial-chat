import os
import unicodedata
from datetime import date, datetime

import plaid
import streamlit as st
from dotenv import load_dotenv
from plaid.api import plaid_api
from plaid.model.accounts_balance_get_request import AccountsBalanceGetRequest
from plaid.model.item_public_token_exchange_request import (
    ItemPublicTokenExchangeRequest,
)
from plaid.model.products import Products
from plaid.model.sandbox_public_token_create_request import (
    SandboxPublicTokenCreateRequest,
)
from plaid.model.transactions_sync_request import TransactionsSyncRequest


load_dotenv()
PLAID_CLIENT_ID = os.getenv("PLAID_CLIENT_ID")
PLAID_SECRET = os.getenv("PLAID_SECRET")
PLAID_ENV = os.getenv("PLAID_ENV", "sandbox")

INSTITUTION_ID = "ins_109508"
DEMO_NOTICE = (
    "Aviso: esta demonstração usa exclusivamente dados fictícios do Plaid Sandbox."
)


def create_plaid_client():
    plaid_env = PLAID_ENV.strip().lower()
    if plaid_env != "sandbox":
        st.error("Defina PLAID_ENV=sandbox no arquivo .env para continuar.")
        st.stop()

    if not PLAID_CLIENT_ID or not PLAID_SECRET:
        st.error("Configure PLAID_CLIENT_ID e PLAID_SECRET no arquivo .env.")
        st.stop()

    configuration = plaid.Configuration(
        host=plaid.Environment.Sandbox,
        api_key={"clientId": PLAID_CLIENT_ID, "secret": PLAID_SECRET},
    )
    return plaid_api.PlaidApi(plaid.ApiClient(configuration))


def create_sandbox_item(client):
    public_token_response = client.sandbox_public_token_create(
        SandboxPublicTokenCreateRequest(
            institution_id=INSTITUTION_ID,
            initial_products=[Products("transactions")],
        )
    )
    exchange_response = client.item_public_token_exchange(
        ItemPublicTokenExchangeRequest(
            public_token=public_token_response["public_token"]
        )
    )
    st.session_state.plaid_access_token = exchange_response["access_token"]
    st.session_state.transaction_cursor = None
    st.session_state.synced_transactions = {}


def format_amount(amount, currency):
    if amount is None:
        return "indisponível"
    formatted = f"{float(amount):,.2f}"
    formatted = formatted.replace(",", "_").replace(".", ",").replace("_", ".")
    return f"{currency or 'USD'} {formatted}"


def normalized_text(text):
    return (
        unicodedata.normalize("NFKD", text)
        .encode("ascii", "ignore")
        .decode("ascii")
        .lower()
    )


def get_intent(question):
    text = normalized_text(question)
    if any(word in text for word in ("saldo", "balanco", "balance")):
        return "balance"
    if any(word in text for word in ("gasto", "despesa", "compra", "transacao")):
        return "transactions"
    return None


def get_balance_answer(client):
    response = client.accounts_balance_get(
        AccountsBalanceGetRequest(
            access_token=st.session_state.plaid_access_token
        )
    )
    accounts = response["accounts"]
    if not accounts:
        return "Não encontrei contas de demonstração para este item."

    lines = ["Este é o saldo das suas contas de demonstração:"]
    for account in accounts:
        balances = account["balances"]
        currency = balances.get("iso_currency_code") or "USD"
        current = format_amount(balances.get("current"), currency)
        available = format_amount(balances.get("available"), currency)
        lines.append(
            f"- **{account['name']}**: atual {current}; disponível {available}."
        )
    return "\n".join(lines)


def transaction_date(transaction):
    value = transaction.get("date")
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value[:10])
    return date.min


def sync_transactions(client):
    access_token = st.session_state.plaid_access_token
    cursor = st.session_state.transaction_cursor
    transactions = dict(st.session_state.synced_transactions)

    while True:
        request_fields = {"access_token": access_token, "count": 500}
        if cursor:
            request_fields["cursor"] = cursor
        response = client.transactions_sync(
            TransactionsSyncRequest(**request_fields)
        )

        for transaction in response["added"]:
            transactions[transaction["transaction_id"]] = transaction
        for transaction in response["modified"]:
            transactions[transaction["transaction_id"]] = transaction
        for transaction in response["removed"]:
            transactions.pop(transaction["transaction_id"], None)

        cursor = response["next_cursor"]
        if not response["has_more"]:
            break

    st.session_state.transaction_cursor = cursor
    st.session_state.synced_transactions = transactions
    return transactions


def get_transactions_answer(client):
    transactions = sync_transactions(client)
    expenses = [
        transaction
        for transaction in transactions.values()
        if transaction.get("amount") is not None
        and transaction["amount"] > 0
    ]
    expenses.sort(key=transaction_date, reverse=True)

    if not expenses:
        return (
            "Ainda não há gastos disponíveis neste item Sandbox. "
            "Os dados de transações de demonstração podem levar alguns instantes para aparecer."
        )

    lines = ["Aqui estão seus gastos mais recentes de demonstração:"]
    for transaction in expenses[:10]:
        name = transaction.get("merchant_name") or transaction.get("name") or "Gasto"
        when = transaction_date(transaction)
        when_text = when.strftime("%d/%m/%Y") if when != date.min else "data indisponível"
        currency = transaction.get("iso_currency_code") or "USD"
        pending = " (pendente)" if transaction.get("pending") else ""
        amount = format_amount(transaction["amount"], currency)
        lines.append(f"- **{name}** — {amount} em {when_text}{pending}.")
    return "\n".join(lines)


def answer_question(client, question):
    intent = get_intent(question)
    if intent == "balance":
        return get_balance_answer(client)
    if intent == "transactions":
        return get_transactions_answer(client)
    return (
        "Posso ajudar com perguntas sobre seu saldo ou seus últimos gastos. "
        "Por exemplo: “Qual é meu saldo?” ou “Quais foram meus últimos gastos?”"
    )


st.set_page_config(page_title="Chat Financeiro de Demonstração", page_icon="💬")
st.title("Chat Financeiro")
st.warning(DEMO_NOTICE, icon="⚠️")
st.caption("Conectado exclusivamente ao Plaid Sandbox.")

plaid_client = create_plaid_client()
if not st.session_state.get("plaid_access_token"):
    try:
        create_sandbox_item(plaid_client)
    except plaid.ApiException as exc:
        st.error(f"Não foi possível criar o item de demonstração no Plaid Sandbox: {exc}")
        st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Pergunte sobre seu saldo ou seus últimos gastos")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    try:
        answer = answer_question(plaid_client, question)
    except plaid.ApiException as exc:
        st.error(f"Erro ao consultar o Plaid Sandbox: {exc}")
        answer = "Não consegui consultar os dados de demonstração desta vez."

    answer = f"_{DEMO_NOTICE}_\n\n{answer}"
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)
