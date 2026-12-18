"""Agente organizador de tarefas no Trello (Google ADK + Gemini).

Ferramentas: contexto temporal, adicionar, listar, mudar status e remover tarefas.
Melhorias em relacao ao repositorio base:
- aceita status com ou sem acento e variacoes (concluido/concluida/pronto);
- ferramenta de remover tarefa;
- try/except em todas as ferramentas;
- conexao com o Trello centralizada em uma unica funcao.
"""

import os
import unicodedata
from datetime import datetime, timezone

from dotenv import load_dotenv
from google.adk.agents import Agent
from trello import TrelloClient

load_dotenv()

BOARD_NAME = os.getenv("TRELLO_BOARD_NAME", "DIO")

STATUS_LISTAS = {
    "a fazer": "A fazer",
    "pendente": "A fazer",
    "em andamento": "Em andamento",
    "fazendo": "Em andamento",
    "concluido": "Concluído",
    "concluida": "Concluído",
    "pronto": "Concluído",
    "feito": "Concluído",
}


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.strip().lower()


def _cliente_e_quadro():
    """Conexao unica com o Trello; retorna (cliente, quadro) ou (None, erro)."""
    try:
        cliente = TrelloClient(
            api_key=os.environ["TRELLO_API_KEY"],
            api_secret=os.environ["TRELLO_API_SECRET"],
            token=os.environ["TRELLO_TOKEN"],
        )
        for quadro in cliente.list_boards():
            if _normalizar(quadro.name) == _normalizar(BOARD_NAME):
                return cliente, quadro
        return None, f"Quadro '{BOARD_NAME}' nao encontrado."
    except KeyError as erro:
        return None, f"Variavel de ambiente ausente: {erro}. Confira o .env."
    except Exception as erro:  # noqa: BLE001
        return None, f"Erro ao conectar no Trello: {erro}"


def _lista_por_status(quadro, status: str):
    nome = STATUS_LISTAS.get(_normalizar(status))
    if not nome:
        return None
    for lista in quadro.list_lists():
        if _normalizar(lista.name) == _normalizar(nome):
            return lista
    return None


def contexto_temporal() -> dict:
    """Retorna a data e hora atuais para o agente situar o usuario."""
    agora = datetime.now(timezone.utc).astimezone()
    return {"data": agora.strftime("%d/%m/%Y"), "hora": agora.strftime("%H:%M")}


def adicionar_tarefa(nome: str, descricao: str = "") -> dict:
    """Cria um card na lista 'A fazer' com nome, descricao e data de hoje."""
    _, quadro = _cliente_e_quadro()
    if quadro is None or isinstance(quadro, str):
        return {"status": "erro", "mensagem": str(quadro)}
    try:
        lista = _lista_por_status(quadro, "a fazer")
        if lista is None:
            return {"status": "erro", "mensagem": "Lista 'A fazer' nao encontrada."}
        hoje = datetime.now(timezone.utc).astimezone()
        card = lista.add_card(name=nome, desc=descricao, due=hoje)
        return {"status": "ok", "tarefa": card.name, "lista": lista.name}
    except Exception as erro:  # noqa: BLE001
        return {"status": "erro", "mensagem": str(erro)}


def listar_tarefas(status: str = "todas") -> dict:
    """Lista tarefas de um status (a fazer/em andamento/concluido) ou todas."""
    _, quadro = _cliente_e_quadro()
    if quadro is None or isinstance(quadro, str):
        return {"status": "erro", "mensagem": str(quadro)}
    try:
        resultado = {}
        for lista in quadro.list_lists():
            if _normalizar(status) != "todas" and _normalizar(lista.name) != _normalizar(STATUS_LISTAS.get(_normalizar(status), "")):
                continue
            resultado[lista.name] = [card.name for card in lista.list_cards()]
        return {"status": "ok", "tarefas": resultado}
    except Exception as erro:  # noqa: BLE001
        return {"status": "erro", "mensagem": str(erro)}


def mudar_status_tarefa(nome: str, novo_status: str) -> dict:
    """Move o card da tarefa para a lista do novo status."""
    _, quadro = _cliente_e_quadro()
    if quadro is None or isinstance(quadro, str):
        return {"status": "erro", "mensagem": str(quadro)}
    try:
        destino = _lista_por_status(quadro, novo_status)
        if destino is None:
            return {"status": "erro", "mensagem": f"Status invalido: {novo_status}"}
        for lista in quadro.list_lists():
            for card in lista.list_cards():
                if _normalizar(card.name) == _normalizar(nome):
                    card.change_list(destino.id)
                    return {"status": "ok", "tarefa": card.name, "lista": destino.name}
        return {"status": "erro", "mensagem": f"Tarefa nao encontrada: {nome}"}
    except Exception as erro:  # noqa: BLE001
        return {"status": "erro", "mensagem": str(erro)}


def remover_tarefa(nome: str) -> dict:
    """Remove (arquiva) o card da tarefa informada."""
    _, quadro = _cliente_e_quadro()
    if quadro is None or isinstance(quadro, str):
        return {"status": "erro", "mensagem": str(quadro)}
    try:
        for lista in quadro.list_lists():
            for card in lista.list_cards():
                if _normalizar(card.name) == _normalizar(nome):
                    card.delete()
                    return {"status": "ok", "removida": card.name}
        return {"status": "erro", "mensagem": f"Tarefa nao encontrada: {nome}"}
    except Exception as erro:  # noqa: BLE001
        return {"status": "erro", "mensagem": str(erro)}


root_agent = Agent(
    name="organizador_de_tarefas",
    model="gemini-2.5-flash",
    description="Agente que organiza as tarefas do dia em um quadro do Trello.",
    instruction=(
        "Voce e um agente de organizacao de tarefas. Ao iniciar a conversa, "
        "use contexto_temporal para saber a data de hoje e pergunte quais sao "
        "as tarefas do dia. Para cada tarefa informada, crie um card com "
        "adicionar_tarefa. Quando o usuario contar o que ja fez ou esta fazendo, "
        "mova o card com mudar_status_tarefa. Use listar_tarefas para mostrar "
        "o que falta e remover_tarefa apenas quando o usuario pedir para apagar. "
        "Seja cordial, confirme cada acao e pergunte se ha algo mais."
    ),
    tools=[contexto_temporal, adicionar_tarefa, listar_tarefas, mudar_status_tarefa, remover_tarefa],
)
