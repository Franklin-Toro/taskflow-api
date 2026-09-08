from pydantic import BaseModel
from fastapi import FastAPI
import models
from database import engine

models.Base.metadata.create_all(bind=engine)

class UsuarioCreate(BaseModel):
    nombre: str
    email: str
    password: str

class TareaCreate(BaseModel):
    titulo: str
    descripcion: str
    estado: str
    proyecto_id: int 
    usuario_asignado_id: int


app = FastAPI()
@app.post("/usuarios")
def crear_usuario(usuario: UsuarioCreate):
    return usuario

@app.post("/tareas")
def crear_tarea(tarea: TareaCreate):
    return tarea


@app.get("/")
def saludo_fastAPI():
    return{"saludo":"Franklin"}