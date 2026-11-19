from pydantic import BaseModel, ConfigDict

class UsuarioCreate(BaseModel):
    nombre: str
    email: str
    password: str

class UsuarioResponse(BaseModel):
    id: int
    nombre: str
    email: str
    rol_id: int

    model_config = ConfigDict(from_attributes=True)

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
