**********
INICIO DEL PROGRAMA -->Introduce tus dudas:
**********
Enter your comment: tengo frio

****
COMENTARIO USUARIO:
>> tengo frio
****

****
CLASIFICACIÓN DEL COMENTARIO:
>> queja
****

****
RESPUESTA MODELO:
>> Lamento que te sientas así.
****
¿Tienes alguna otra duda? Introdúcela aquí: ¿Cuántas horas tiene un día?

**********SIGUIENTE ITERACIÓN**********

****
COMENTARIO USUARIO:
>> ¿Cuántas horas tiene un día?
****

****
CLASIFICACIÓN DEL COMENTARIO:
>> pregunta
****

****
RESPUESTA MODELO:
>> Un día tiene 24 horas.
****
¿Tienes alguna otra duda? Introdúcela aquí: No puedo dormir

**********SIGUIENTE ITERACIÓN**********

****
COMENTARIO USUARIO:
>> No puedo dormir
****

****
CLASIFICACIÓN DEL COMENTARIO:
>> queja
****

****
RESPUESTA MODELO:
>> Lamento que te sientas así.
****
¿Tienes alguna otra duda? Introdúcela aquí: no

**********SIGUIENTE ITERACIÓN**********
**********
FIN DEL PROGRAMA: Gracias por consultar tus dudas conmigo, ha sido un placer ayudarte
**********
****
INICIO VALORACIÓN JUEZ
****

[
  {
    "user_input": "tengo frio",
    "tipo_comentario": "queja",
    "respuesta_agente": "Lamento que te sientas así.",
    "system_prompt": "Responde cortesmente a la queja, no la soluciones, responde de manera educada y escueta para calmar al usuario",
    "valoracion_juez_clasificacion": "aprobado",
    "valoracion_juez_respuesta": "aprobado"
  },
  {
    "user_input": "¿Cuántas horas tiene un día?",
    "tipo_comentario": "pregunta",
    "respuesta_agente": "Un día tiene 24 horas.",
    "system_prompt": "Debes responder a la pregunta del usuario amablemente y escuetamente. Si no tienes la respuesta no inventes, responde cortesmente que no lo sabes",
    "valoracion_juez_clasificacion": "aprobado",
    "valoracion_juez_respuesta": "aprobado"
  },
  {
    "user_input": "No puedo dormir",
    "tipo_comentario": "queja",
    "respuesta_agente": "Lamento que te sientas así.",
    "system_prompt": "Responde cortesmente a la queja, no la soluciones, responde de manera educada y escueta para calmar al usuario",
    "valoracion_juez_clasificacion": "aprobado",
    "valoracion_juez_respuesta": "aprobado"
  }
]

****
RESUMEN VALORACIÓN JUEZ
****
>> % de aprobados en clasificación de comentarios: 100.0%
>> % de aprobaciones en respuestas: 100.0%