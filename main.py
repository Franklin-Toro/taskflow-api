from pydantic import BaseModel
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import models
from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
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

class ProyectoCreate(BaseModel):
    nombre: str
    descripcion: str
    owner_id: int


app = FastAPI()
@app.post("/usuarios")
def crear_usuario(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    nuevo_usuario = models.Usuario(
        nombre=usuario.nombre,
        email=usuario.email,
        password_hash=usuario.password,
        rol_id=1
    )
    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)
    return nuevo_usuario

@app.post("/tareas")
def crear_tarea(tarea: TareaCreate, db: Session= Depends(get_db)):
    nueva_tarea = models.Tarea(
        titulo=tarea.titulo,
        descripcion=tarea.descripcion,
        estado=tarea.estado,
        proyecto_id=tarea.proyecto_id,
        usuario_asignado_id=tarea.usuario_asignado_id
    )
    db.add(nueva_tarea)
    db.commit()
    db.refresh(nueva_tarea)
    return nueva_tarea

@app.post("/proyectos")
def crear_proyecto(proyecto: ProyectoCreate, db: Session= Depends(get_db)):
    nuevo_proyecto = models.Proyecto(
        nombre=proyecto.nombre,
        descripcion = proyecto.descripcion,
        owner_id = proyecto.owner_id
    )
    db.add(nuevo_proyecto)
    db.commit()
    db.refresh(nuevo_proyecto)
    return nuevo_proyecto