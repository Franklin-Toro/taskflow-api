from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    rol_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    nombre = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)

class Rol(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)

class Proyecto(Base):
    __tablename__ ="proyectos"

    id = Column(Integer,primary_key=True, index=True)
    nombre = Column( String, nullable=False)
    descripcion = Column(String, nullable=False)
    owner_id = Column(Integer,ForeignKey("usuarios.id"), nullable=False)

class Tarea(Base):
    __tablename__ ="tareas"

    id = Column(Integer,primary_key=True, index=True)
    titulo = Column(String, nullable=False)
    descripcion = Column(String, nullable=False)
    estado = Column(String, nullable=False)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=False)
    usuario_asignado_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)


