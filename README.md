# Agente Trello - Fluxo de Trabalho

Projeto do bootcamp **CI&T - Do Prompt ao Agente** (DIO): agente em Python com **Google ADK** e **Gemini** que organiza as tarefas do dia em um quadro do **Trello** a partir de uma conversa.

## O que o agente faz

- Começa a conversa perguntando as tarefas do dia, já com a data de hoje (`contexto_temporal`).
- Cria um card para cada tarefa, com nome, descrição e data (`adicionar_tarefa`).
- Lista as tarefas, todas ou só as de um status (`listar_tarefas`).
- Move o card entre **A fazer**, **Em andamento** e **Concluído** (`mudar_status_tarefa`).
- Remove uma tarefa quando você pede (`remover_tarefa`).

Cada função Python em `agent.py` vira uma ferramenta do agente.

## Como configurar

1. No Trello, crie um quadro (padrão: `DIO`) com as listas **A fazer**, **Em andamento** e **Concluído**.
2. Registre um aplicativo no portal de Power-Ups do Trello e gere **API key**, **secret** e **token**.
3. Crie uma chave gratuita no Google AI Studio.
4. Copie `.env.exemplo` para `.env` e preencha as credenciais. Nunca versione o `.env` (ele está no `.gitignore`).
5. Crie o ambiente e instale as dependências (Python 3.10+):

```bash
python -m venv .venv
pip install -r requirements.txt
adk web
```

6. Converse com o agente na interface do `adk web` e acompanhe os cards no quadro.

## Melhorias escolhidas

- Aceita status com ou sem acento e variações (`concluido`, `concluída`, `pronto`, `feito`, `fazendo`, `pendente`), corrigindo o erro de status inválido mostrado na aula.
- Ferramenta `remover_tarefa`, prometida na instrução e ausente no código base.
- `try/except` em todas as ferramentas, com mensagens de erro claras.
- Conexão com o Trello centralizada em `_cliente_e_quadro()`, sem repetição em cada ferramenta.
- Nome do quadro configurável por `TRELLO_BOARD_NAME`.

## Como foi testado

- Revisão do código contra o repositório base da DIO (`agents/agent04`) e contra as aulas do projeto.
- Conferência de sintaxe e estrutura de `agent.py`, `requirements.txt`, `.env.exemplo` e `.gitignore` neste repositório.
- O teste ao vivo no `adk web` exige as credenciais pessoais do Trello e do Google AI Studio no `.env`; por segurança, nenhuma chave foi versionada.

## Autor

Caike Fernando (`caike_sbar` na DIO / `LordGerente` no GitHub).
