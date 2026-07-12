# Crônicas do Abismo

Jogo de RPG de mesa para computador em Python, com interface desktop em PySide6, persistência em SQLite e arquitetura modular.

## Requisitos

- Python 3.12 ou superior
- Pip

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

```bash
python main.py
```

## Recursos da primeira entrega

- Menu principal
- Criação básica de personagem
- Campanha demonstrativa salva em SQLite
- Tela principal com visual sombrio
- Área de narrativa
- Campo de ações em texto
- Painel de status
- Inventário básico
- Ficha do personagem
- Rolagem de `d20` com animação simples
- `FakeGameMaster`
- Cena inicial de **A Névoa de Valedouro**
- Salvamento e carregamento

## Estrutura

O projeto foi organizado para separar:

- interface
- regras
- inteligência artificial
- persistência
- conteúdo
- gerenciamento de mundo

