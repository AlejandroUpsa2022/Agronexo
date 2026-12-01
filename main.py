import json
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import ollama

app = FastAPI()

# Permitir peticiones desde el frontend local (index.html)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Consulta(BaseModel):
    pregunta: str

def cargar_datos():
    ruta_json = os.path.join(os.path.dirname(__file__), "agronomia_data.json")
    with open(ruta_json, "r", encoding="utf-8") as archivo:
        return json.load(archivo)

def buscar_contexto(pregunta: str, datos: list) -> str:
    palabras = [p.lower() for p in pregunta.split() if len(p) > 3]
    resultados = []

    for item in datos:
        texto_completo = f"{item['tema']} {item['informacion']}".lower()
        if any(palabra in texto_completo for palabra in palabras):
            resultados.append(f"- {item['tema']}: {item['informacion']}")

    if resultados:
        return "\n".join(resultados)
    
    # Respaldo: enviar toda la base si no hay coincidencia directa por palabra clave
    return "\n".join([f"- {item['tema']}: {item['informacion']}" for item in datos])

@app.post("/consultar")
def consultar_ia(consulta: Consulta):
    datos = cargar_datos()
    contexto = buscar_contexto(consulta.pregunta, datos)

    prompt = f"""Eres AgroNexo, un asistente experto en agronomía, ganadería y avicultura.
Responde de forma clara, técnica y directa basándote principalmente en la siguiente información:

{contexto}

Pregunta del usuario: {consulta.pregunta}
"""

    respuesta = ollama.chat(
        model="llama3.2",
        messages=[{"role": "user", "content": prompt}]
    )

    return {"respuesta": respuesta["message"]["content"]}