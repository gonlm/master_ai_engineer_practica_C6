# %%
from dotenv import load_dotenv
from langfuse import get_client
from langfuse.langchain import CallbackHandler

load_dotenv()

langfuse = get_client()
languse_handler = CallbackHandler()

# %%
#**** 1. IMPORTACIONES ****#

from langchain_core.messages import BaseMessage, ToolMessage, AIMessage, HumanMessage, SystemMessage
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.types import Command
from typing import TypedDict, Annotated, Sequence, NotRequired
from dotenv import load_dotenv
from IPython.display import Image, display
import json

# %%
#**** 2. ESTADO ****#

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    tipo_comentario: NotRequired[str] # Lo marcamos como opcional para no tener que pasar su valor en la invocación del agente

#**** 3. MODELO ****#

modelo = ChatOllama(model="gemma4:e2b")

# %%
#**** 3. FUNCIONES NODOS ****#

system_prompt_comentario = "Únicamente debeces decidir si el comentario del usuario es una pregunta o una queja. Tu respuesta solo debe contener la palabra `pregunta` o la palabra `queja`, nada más"
system_prompt_pregunta = "Debes responder a la pregunta del usuario amablemente y escuetamente. Si no tienes la respuesta no inventes, responde cortesmente que no lo sabes"
system_prompt_queja = "Responde cortesmente a la queja, no la soluciones, responde de manera educada y escueta para calmar al usuario"

def decidir_tipo_comentario(state: AgentState) -> AgentState:
    # Recorremos en sentido inverso la lista de mensajes comprobando si son del tipo "HumanMessage", y capturamos con "next" el primero que cumple esa condición
    # De esta manera obtenemos el último mensaje del tipo "HumanMessage" para poder inyectarlo en la llamada al modelo. 
    comentario_usuario = next((mensaje for mensaje in reversed(state["messages"]) if isinstance(mensaje, HumanMessage)), None)
    respuesta_modelo = modelo.invoke([
        SystemMessage(content=system_prompt_comentario),
        comentario_usuario, # --> comentario_usuario ya es del tipo HumanMessage, así que no es necesario hacer "HumanMessage(content=comentario_usuario)"
        ])
    print(f"\n****\nCOMENTARIO USUARIO:\n>> {comentario_usuario.content}\n****")
    print(f"\n****\nCLASIFICACIÓN DEL COMENTARIO:\n>> {respuesta_modelo.content}\n****")
    return {"tipo_comentario": respuesta_modelo.content,
            "messages": [respuesta_modelo]}

def decidir_siguiente_nodo(state: AgentState) -> str:
    if state["tipo_comentario"].lower() == "pregunta":
        return "edge_responder_pregunta"
    elif state["tipo_comentario"].lower() == "queja":
        return "edge_gestionar_queja"

def responder_pregunta(state: AgentState) -> dict:
    comentario_usuario = next((mensaje for mensaje in reversed(state["messages"]) if isinstance(mensaje, HumanMessage)), None)
    respuesta_modelo = modelo.invoke([
        SystemMessage(content=system_prompt_pregunta),
        comentario_usuario
    ])
    print(f"\n****\nRESPUESTA MODELO:\n>> {respuesta_modelo.content}\n****")
    return {
        "messages": [respuesta_modelo]
    }

def responder_queja(state: AgentState) -> dict:
    comentario_usuario = next((mensaje for mensaje in reversed(state["messages"]) if isinstance(mensaje, HumanMessage)), None)
    respuesta_modelo = modelo.invoke([
        SystemMessage(content=system_prompt_queja),
        comentario_usuario
    ])
    print(f"\n****\nRESPUESTA MODELO:\n>> {respuesta_modelo.content}\n****")
    return {
        "messages": [respuesta_modelo]
    }
    

# %%
#**** 4. GRAFO, NODOS Y EDGES ****#

graph = StateGraph(AgentState)

graph.add_node("nodo_decidir_comentario", decidir_tipo_comentario)
graph.add_node("nodo_responder_pregunta", responder_pregunta)
graph.add_node("nodo_responder_queja", responder_queja)

graph.add_conditional_edges(
    "nodo_decidir_comentario",
    decidir_siguiente_nodo,
    {
        "edge_responder_pregunta": "nodo_responder_pregunta",
        "edge_gestionar_queja": "nodo_responder_queja"
    }
)

graph.add_edge(START, "nodo_decidir_comentario")
graph.add_edge("nodo_responder_pregunta", END)
graph.add_edge("nodo_responder_queja", END)

agent = graph.compile()

#display(Image(agent.get_graph().draw_mermaid_png()))

# %%

if __name__ == "__main__":

    print("**********\nINICIO DEL PROGRAMA -->Introduce tus dudas:\n**********")
    user_input = input("Enter your comment: ")
    interacciones: list[dict[str, str]] = []

    while user_input.lower() != "no":

        info_iteracion = {}
        info_iteracion["user_input"] = user_input
        
        respuesta_agente = agent.invoke(
            {"messages":[HumanMessage(user_input)],},
            config={"callbacks": [languse_handler]}
            )

        info_iteracion["tipo_comentario"] = respuesta_agente["tipo_comentario"]
        info_iteracion["respuesta_agente"] = next(respuesta.content for respuesta in reversed(respuesta_agente["messages"]) if isinstance(respuesta, AIMessage))
        if respuesta_agente["tipo_comentario"].lower() == "pregunta":
            info_iteracion["system_prompt"] = system_prompt_pregunta
        elif respuesta_agente["tipo_comentario"].lower() == "queja":
            info_iteracion["system_prompt"] = system_prompt_queja
        interacciones.append(info_iteracion)
        
        user_input= input("¿Tienes alguna otra duda? Introdúcela aquí: ")
        print("\n**********SIGUIENTE ITERACIÓN**********")

    print("**********\nFIN DEL PROGRAMA: Gracias por consultar tus dudas conmigo, ha sido un placer ayudarte\n**********")

    print("****\nINICIO VALORACIÓN JUEZ\n****\n")

    modelo_juez = ChatOllama(model="gemma4:e2b")
    system_prompt_juez = "Eres un juez que debe valorar qué tan bien ha hecho el trabajo el agente en función de su system prompt. Recibirás un diccionario con el {user_input}, la clasificación del comentario entre 'queja' o 'pregunta' en {tipo_comentario}, las instrucciones que debe seguir el agente para responder en {system_prompt} y la respuesta del agente {respuesta_agente}. Debes valorar si el comentario está bien clasificado (aprobado) o no (suspendido) entre 'queja' y 'pregunta' y añadir 'aprobado' o 'suspendido' en 'valoracion_juez_clasificacion'. Si {respuesta_agente} sigue las instrucciones añade 'aprobado' a 'valoracion_juez_respuesta', añade 'suspendido' si no sigue las instrucciones"
    class SalidaJuez(TypedDict):
        valoracion_juez_clasificacion: str
        valoracion_juez_respuesta: str

    for dicc in interacciones:
        respuesta_juez = modelo_juez.with_structured_output(SalidaJuez).invoke([
            SystemMessage(content=system_prompt_juez),
            HumanMessage(content=json.dumps(dicc, ensure_ascii=False)),
        ])
        dicc["valoracion_juez_clasificacion"] = respuesta_juez["valoracion_juez_clasificacion"]
        dicc["valoracion_juez_respuesta"] = respuesta_juez["valoracion_juez_respuesta"]

    print(json.dumps(interacciones, ensure_ascii=False, indent=2))

    print("\n****\nRESUMEN VALORACIÓN JUEZ\n****")

    total_interacciones = len(interacciones)

    aprobaciones_clasificacion = sum(i["valoracion_juez_clasificacion"] == "aprobado" for i in interacciones) # itera sobre las claves y suma el valor de la comparación: 1 si es True y 0 si el False
    aprobaciones_respuesta = sum(i["valoracion_juez_respuesta"] == "aprobado" for i in interacciones) # lo mismo que la línea anterior

    print(f">> % de aprobados en clasificación de comentarios: {(aprobaciones_clasificacion/total_interacciones)*100}%")
    print(f">> % de aprobaciones en respuestas: {(aprobaciones_respuesta/total_interacciones)*100}%")






