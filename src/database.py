import os

from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError


class Database:
    def __init__(self):
        """Initializes the connection to the database - PostgreSQL"""
        self.url = os.environ['DB_URL']

        try:
            self.engine = create_engine(
                self.url,
            )
        except SQLAlchemyError as e:
            print(f'Error connecting to PostgreSQL: {e}')