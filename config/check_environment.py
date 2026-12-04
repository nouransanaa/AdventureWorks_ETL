
import pandas as pd
import numpy as np
import sqlalchemy
import psycopg2
from dotenv import load_dotenv

load_dotenv()

print("Environnement ETL prêt !")
print("Pandas :", pd.__version__)
print("NumPy :", np.__version__)
print("SQLAlchemy :", sqlalchemy.__version__)
print("Psycopg2 :", psycopg2.__version__)
