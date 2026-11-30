from datetime import datetime
from flask import Flask, jsonify, render_template, request

from models import (
    AgendaError,
    Compromisso,
    GerenciadorAgenda,
    ItemNaoEncontradoError,
    Tarefa,
)

app = Flask(__name__)
agenda = GerenciadorAgenda("agenda_dados.json")


def serializar_item(item):
    """Adiciona datas no formato ISO (datetime-local) para facilitar a edição no HTML."""
    dados = item.to_dict()
    if isinstance(item, Tarefa):
        dados["prazo_iso"] = item.prazo.strftime("%Y-%m-%dT%H:%M")
    elif isinstance(item, Compromisso):
        dados["data_inicio_iso"] = item.data_inicio.strftime("%Y-%m-%dT%H:%M")
        dados["data_fim_iso"] = item.data_fim.strftime("%Y-%m-%dT%H:%M")
    return dados


@app.route("/")
def index():
    return render_template("index.html")


# LISTAR (Agenda Unificada ou por Módulo + Filtro de Tipo)
@app.route("/api/itens", methods=["GET"])
def listar_itens():
    modulo = request.args.get("modulo", "Todos")
    tipo = request.args.get("tipo", "Todos")
    tipo_filtro = None if tipo == "Todos" else tipo

    try:
        if modulo == "Todos":
            itens = agenda.obter_agenda_unificada(tipo=tipo_filtro)
        else:
            itens = agenda.listar_por_modulo(modulo, tipo=tipo_filtro)

        # Contagem para os badges da sidebar
        contadores = {"Todos": len(agenda.obter_agenda_unificada())}
        for nome_mod in agenda.listar_modulos():
            contadores[nome_mod] = len(agenda.listar_por_modulo(nome_mod))

        return jsonify({
            "itens": [serializar_item(i) for i in itens],
            "contadores": contadores,
        })
    except AgendaError as e:
        return jsonify({"erro": str(e)}), 404


# ADICIONAR (Tarefa ou Compromisso)
@app.route("/api/itens", methods=["POST"])
def adicionar_item():
    dados = request.get_json() or {}
    tipo = dados.get("tipo")

    try:
        if tipo == "Tarefa":
            item = Tarefa(
                titulo=dados["titulo"],
                descricao=dados.get("descricao", ""),
                modulo=dados["modulo"],
                prazo=datetime.fromisoformat(dados["prazo"]),
                prioridade=dados.get("prioridade", "Média"),
            )
        elif tipo == "Compromisso":
            item = Compromisso(
                titulo=dados["titulo"],
                descricao=dados.get("descricao", ""),
                modulo=dados["modulo"],
                data_inicio=datetime.fromisoformat(dados["data_inicio"]),
                data_fim=datetime.fromisoformat(dados["data_fim"]),
                local=dados.get("local", "Não informado"),
                prioridade=dados.get("prioridade", "Média"),
            )
        else:
            return jsonify({"erro": "Tipo inválido. Use 'Tarefa' ou 'Compromisso'."}), 400

        agenda.adicionar_item(item)
        return jsonify(serializar_item(item)), 201

    except (KeyError, ValueError, AgendaError) as e:
        return jsonify({"erro": str(e)}), 400


# EDITAR
@app.route("/api/itens/<item_id>", methods=["PUT"])
def editar_item(item_id):
    dados = request.get_json() or {}
    campos = {}

    try:
        for campo in ("titulo", "descricao", "prioridade", "local"):
            if campo in dados:
                campos[campo] = dados[campo]

        if "prazo" in dados and dados["prazo"]:
            campos["prazo"] = datetime.fromisoformat(dados["prazo"])
        if "data_inicio" in dados and dados["data_inicio"]:
            campos["data_inicio"] = datetime.fromisoformat(dados["data_inicio"])
        if "data_fim" in dados and dados["data_fim"]:
            campos["data_fim"] = datetime.fromisoformat(dados["data_fim"])

        agenda.editar_item(item_id, **campos)
        item_atualizado = agenda.buscar_por_id(item_id)
        return jsonify(serializar_item(item_atualizado)), 200

    except ItemNaoEncontradoError as e:
        return jsonify({"erro": str(e)}), 404
    except (ValueError, AgendaError) as e:
        return jsonify({"erro": str(e)}), 400


# CONCLUIR / REABRIR (Somente Tarefa)
@app.route("/api/itens/<item_id>/concluir", methods=["PATCH"])
def alternar_conclusao(item_id):
    try:
        item = agenda.buscar_por_id(item_id)
        if not isinstance(item, Tarefa):
            return jsonify({"erro": "Apenas tarefas podem ser marcadas como concluídas."}), 400

        agenda.editar_item(item_id, concluida=not item.concluida)
        return jsonify(serializar_item(item)), 200

    except ItemNaoEncontradoError as e:
        return jsonify({"erro": str(e)}), 404


# EXCLUIR
@app.route("/api/itens/<item_id>", methods=["DELETE"])
def excluir_item(item_id):
    try:
        agenda.excluir_item(item_id)
        return jsonify({"mensagem": "Item excluído com sucesso."}), 200
    except ItemNaoEncontradoError as e:
        return jsonify({"erro": str(e)}), 404


if __name__ == "__main__":
    app.run(debug=True)
