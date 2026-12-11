import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import models
from database import engine, get_db, SessionLocal
from schemas import UsuarioCreate, UsuarioResponse, TareaCreate, ProyectoCreate
from security import hasher, crear_token, obtener_usuario_actual

models.Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    db = SessionLocal()
    try:
        if db.query(models.Rol).count() == 0:
            db.add(models.Rol(nombre="Administrador"))
            db.commit()
    finally:
        db.close()
    yield

app = FastAPI(lifespan=lifespan)

origenes = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origenes,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(models.Usuario.email == form.username).first()
    if usuario is None or not hasher.verify(form.password, usuario.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    token = crear_token({"sub": str(usuario.id)})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/usuarios", response_model=UsuarioResponse)
def crear_usuario(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    existente= db.query(models.Usuario).filter(models.Usuario.email == usuario.email).first()
    if existente is not None:
        raise HTTPException(status_code=409, detail = "EL correo ya esta registrado")
    nuevo_usuario = models.Usuario(
        nombre=usuario.nombre,
        email=usuario.email,
        password_hash=hasher.hash(usuario.password),
        rol_id=1
    )
    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)
    return nuevo_usuario

@app.post("/tareas")
def crear_tarea(tarea: TareaCreate, db: Session = Depends(get_db), usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    proyecto = db.query(models.Proyecto).filter(models.Proyecto.id == tarea.proyecto_id).first()
    if proyecto is None:
        raise HTTPException(status_code=404, detail="El proyecto no existe")
    usuario = db.query(models.Usuario).filter(models.Usuario.id == tarea.usuario_asignado_id).first()
    if usuario is None:
        raise HTTPException(status_code=404, detail="El usuario asignado no existe")
    nueva_tarea = models.Tarea(
        titulo=tarea.titulo,
        descripcion=tarea.descripcion,
        estado=tarea.estado,
        proyecto_id=tarea.proyecto_id,
        usuario_asignado_id=tarea.usuario_asignado_id,
    )
    db.add(nueva_tarea)
    db.commit()
    db.refresh(nueva_tarea)
    return nueva_tarea

@app.post("/proyectos")
def crear_proyecto(proyecto: ProyectoCreate, db: Session= Depends(get_db), usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    usuario = db.query(models.Usuario).filter(models.Usuario.id == proyecto.owner_id).first()
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuario dueño no existe!")
    nuevo_proyecto = models.Proyecto(
        nombre=proyecto.nombre,
        descripcion = proyecto.descripcion,
        owner_id = proyecto.owner_id
    )
    db.add(nuevo_proyecto)
    db.commit()
    db.refresh(nuevo_proyecto)
    return nuevo_proyecto
#LISTAR USUARIOS
@app.get("/usuarios", response_model=list[UsuarioResponse],dependencies= [Depends(obtener_usuario_actual)])
def listar_usuarios(db: Session = Depends(get_db)):
    return db.query(models.Usuario).all()

@app.get("/usuarios/me", response_model=UsuarioResponse)
def leer_mi_usuario(usuario_actual:models.Usuario = Depends(obtener_usuario_actual)):
    return usuario_actual

@app.get("/usuarios/{usuario_id}",response_model=UsuarioResponse, dependencies=[Depends(obtener_usuario_actual)])
def obtener_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario
#LISTAR TAREAS
@app.get("/tareas", dependencies=[Depends(obtener_usuario_actual)])
def listar_tareas(
    estado: str | None = None,
    usuario_asignado_id: int | None = None,
    proyecto_id: int | None = None,
    db: Session = Depends(get_db),
):
    consulta = db.query(models.Tarea)
    if estado is not None:
        consulta = consulta.filter(models.Tarea.estado == estado)
    if usuario_asignado_id is not None:
        consulta = consulta.filter(models.Tarea.usuario_asignado_id == usuario_asignado_id )
    if proyecto_id is not None:
        consulta = consulta.filter(models.Tarea.proyecto_id == proyecto_id)
    return consulta.all()


@app.get("/tareas/{tarea_id}",dependencies=[Depends(obtener_usuario_actual)])
def obtener_tarea(tarea_id: int,db: Session = Depends(get_db)):
    tarea = db.query(models.Tarea).filter(models.Tarea.id == tarea_id).first()
    if tarea is None:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    return tarea
#LISTAR PROYECTOS 
@app.get("/proyectos",dependencies=[Depends(obtener_usuario_actual)])
def listar_proyectos(db: Session = Depends(get_db)):
    return db.query(models.Proyecto).all()

@app.get("/proyectos/{proyecto_id}",dependencies=[Depends(obtener_usuario_actual)])
def obtener_proyecto(proyecto_id: int,db: Session = Depends(get_db)):
    proyecto = db.query(models.Proyecto).filter(models.Proyecto.id == proyecto_id).first()
    if proyecto is None:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    return proyecto
## ACTUALIZAMOS PROYECTOS
@app.put("/proyectos/{proyecto_id}")
def actualizar_proyecto(proyecto_id: int, datos:ProyectoCreate, db:Session = Depends(get_db), usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    proyecto = db.query(models.Proyecto).filter(models.Proyecto.id == proyecto_id).first()
    if proyecto is None:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    usuario = db.query(models.Usuario).filter(models.Usuario.id == datos.owner_id).first()
    if usuario is None:
        raise HTTPException(status_code=404, detail= "El usuario dueño no existe!")    
    proyecto.nombre = datos.nombre
    proyecto.descripcion = datos.descripcion
    proyecto.owner_id = datos.owner_id
    db.commit()
    db.refresh(proyecto)
    return proyecto
# ACTUALIZAMOS TAREAS
@app.put("/tareas/{tarea_id}")
def actualizar_tarea(tarea_id: int, datos:TareaCreate, db:Session = Depends(get_db), usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    tarea = db.query(models.Tarea).filter(models.Tarea.id == tarea_id).first()
    if  tarea is None:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    proyecto = db.query(models.Proyecto).filter(models.Proyecto.id == datos.proyecto_id).first()
    if proyecto is None:
        raise HTTPException(status_code=404, detail="El proyecto no existe")
    usuario = db.query(models.Usuario).filter(models.Usuario.id == datos.usuario_asignado_id).first()
    if usuario is None:
        raise HTTPException(status_code=404, detail="El usuario asignado no existe")
    tarea.titulo = datos.titulo
    tarea.descripcion = datos.descripcion
    tarea.estado = datos.estado
    tarea.proyecto_id = datos.proyecto_id
    tarea.usuario_asignado_id = datos.usuario_asignado_id
    db.commit()
    db.refresh(tarea)
    return tarea
# delete enpoint
@app.delete("/tareas/{tarea_id}", status_code=204)
def eliminar_tarea(tarea_id: int, db: Session = Depends(get_db), usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    tarea = db.query(models.Tarea).filter(models.Tarea.id == tarea_id).first()
    if tarea is None:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    db.delete(tarea)
    db.commit()


@app.delete("/proyectos/{proyecto_id}", status_code=204)
def eliminar_proyecto(proyecto_id: int, db: Session = Depends(get_db), usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    proyecto = db.query(models.Proyecto).filter(models.Proyecto.id == proyecto_id).first()
    if proyecto is None:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    tarea = db.query(models.Tarea).filter(models.Tarea.proyecto_id == proyecto_id).first()
    if tarea is not None:
        raise HTTPException(status_code =409,detail="No se puede eliminar un Proyecto con tareas asociadas")
    db.delete(proyecto)
    db.commit()







