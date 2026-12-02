import os

from sqlalchemy import create_engine
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Metadatos (nombre, direccion...)
sqlite_file_name = "../database.sqlite"
base_dir = os.path.dirname(os.path.realpath(__file__))

# Crear url con info
database_url = f"sqlite:///{os.path.join(base_dir,sqlite_file_name)}"

engine = create_engine(database_url, echo=True)

# Crea sesiones, que son UTs de la DB
Session = sessionmaker(bind = engine)

# Modelo del que heredan todos los modelos (Tablas)
Base = declarative_base()
