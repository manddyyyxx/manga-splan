# ModuPlan — Agenda Modular Orientada a Objetos

Aplicação web de organização pessoal desenvolvida como trabalho final da disciplina de **Programação Orientada a Objetos (POO)**. O sistema gerencia **Tarefas** e **Compromissos** organizados em módulos independentes (*Pessoal*, *Trabalho* e *Faculdade*), oferecendo visualização individual por módulo e uma **Agenda Unificada**.

---

## Funcionalidades

- **Módulos Independentes:** Visualização separada para *Pessoal*, *Trabalho* e *Faculdade* (com suporte à criação de novos módulos).
- **Agenda Unificada:** Reúne e ordena cronologicamente todos os itens de todos os módulos em uma única tela.
- **Diferenciação de Itens:**
  - **Tarefa:** Possui prazo, prioridade e status (`Pendente` / `Concluída`).
  - **Compromisso:** Possui data/hora de início, término, duração calculada automaticamente e local.
- **Validação de Conflitos:** Impede o agendamento de dois compromissos no mesmo horário, mesmo que pertençam a módulos diferentes.
- **CRUD Completo:** Adicionar, listar, filtrar (por tipo), editar, concluir/reabrir e excluir itens.
- **Persistência em JSON:** Os dados são salvos automaticamente no arquivo `agenda_dados.json`.

---

## Pilares de POO Aplicados

| Pilar / Conceito | Aplicação no Projeto (`models.py`) |
| :--- | :--- |
| **Abstração** | Classe abstrata `ItemAgenda(ABC)` define o contrato comum (`data_referencia`, `esta_atrasado()`, `to_dict()`, `to_storage_dict()`). |
| **Herança** | `Tarefa` e `Compromisso` herdam atributos e validações base de `ItemAgenda`. |
| **Polimorfismo** | Cada subclasse implementa sua própria regra de atraso (`esta_atrasado()`) e ordenação unificada (`data_referencia`). |
| **Encapsulamento** | Atributos protegidos (`_titulo`, `_prazo`, `_data_inicio`, `_data_fim`) controlados via `@property` e *setters* com validação. |
| **Composição / Agregação** | `Modulo` gerencia uma lista de `ItemAgenda`; `GerenciadorAgenda` agrega todos os módulos e coordena a persistência. |
| **Exceções Personalizadas** | Hierarquia própria (`AgendaError`, `DataInvalidaError`, `ConflitoHorarioError`, `ItemNaoEncontradoError`). |

---

## Paleta de Cores

| Cor | Código Hex | Uso na Interface |
| :--- | :---: | :--- |
| Branco | `#FFFFFF` | Fundo dos cartões e sidebar |
| Azul Claro | `#ACE5F2` | Destaque do módulo **Trabalho** e item ativo |
| Ciano Vibrante | `#3DBCD9` | Botões principais e ações de destaque |
| Rosa Claro | `#F2CEE2` | Destaque do módulo **Faculdade** e tags de tarefas |
| Rosa Médio | `#F2ACE0` | Destaque do módulo **Pessoal** e prioridade alta |

---

## Tecnologias Utilizadas

- **Backend:** Python 3.10+ e Flask
- **Frontend:** HTML5, CSS3 e JavaScript (Fetch API)
- **Persistência:** JSON nativo (`json` + `pathlib`)

---

## Estrutura do Projeto

```text
moduplan/
├── .gitignore
├── README.md
├── requirements.txt
├── app.py                # Servidor Flask e rotas da API
├── models.py             # Modelagem POO e persistência em JSON
└── templates/
    └── index.html        # Interface web
