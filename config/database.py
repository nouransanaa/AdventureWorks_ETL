
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Charger le fichier .env situé à la racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Récupérer les paramètres
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

SOURCE_SCHEMA = os.getenv("SOURCE_SCHEMA", "adventureworks")
DW_SCHEMA = os.getenv("DW_SCHEMA", "dw")

# Vérifier les paramètres obligatoires
required = [DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD]

if not all(required):
    raise ValueError("Paramètres de connexion manquants dans .env")

# Construire l'URL de connexion
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME
)

# Créer le moteur SQLAlchemy
engine = create_engine(
    database_url,
    pool_pre_ping=True
)


def test_connection():
    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database(), current_user")
        )

        database, user = result.fetchone()

        schemas = connection.execute(
            text("""
                SELECT schema_name
                FROM information_schema.schemata
                WHERE schema_name IN (:source, :dw)
            """),
            {"source": SOURCE_SCHEMA, "dw": DW_SCHEMA}
        ).scalars().all()

        print("Connexion PostgreSQL réussie !")
        print("Base de données :", database)
        print("Utilisateur :", user)
        print("Schémas trouvés :", schemas)

        if SOURCE_SCHEMA not in schemas or DW_SCHEMA not in schemas:
            raise ValueError("Le schéma source ou DW est introuvable.")


if __name__ == "__main__":
    test_connection()
