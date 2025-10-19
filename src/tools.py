from typing import Any, Dict, Optional, Sequence, Type, Union

import pandas as pd
from langchain_core.callbacks import CallbackManagerForToolRun
from langchain_core.tools import BaseTool
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.engine import Result

from src.database import Database

table_formatting_dict = {
    'tablefmt': 'psql',
    'floatfmt': '.3f',
}


class BaseSQLDatabaseTool(BaseModel):
    """Base tool for interacting with a SQL database."""

    db: Database = Field(exclude=True)

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
    )

    max_rows: int = Field(default=20, description='Maximum number of rows to display from the query')


class QuerySQL2ParquetToolInput(BaseModel):
    """Input for QuerySQL2ParquetDatabaseTool."""

    query: str = Field(description='SQL query to execute')
    path: str = Field(description='Path to save the query results as a parquet file')


class QuerySQL2ParquetDatabaseTool(BaseSQLDatabaseTool, BaseTool):
    """Tool for querying a SQL database and saving the result to a Parquet file.

    .. versionchanged:: 0.3.12

        Renamed from QuerySQLDataBaseTool to QuerySQLDatabaseTool.
        Legacy name still works for backwards compatibility.

    This tool allows executing a SQL query against the database and retrieving the result.
    The result will always be saved as a Parquet file at the specified location.
    If the query is not correct, an error message will be returned.
    If an error is returned, rewrite the query, check the query, and try again.
    """

    name: str = 'sql2parquet_db_query'
    description: str = """
    Execute a SQL query against the database, save the result to a Parquet file, and return the result.
    Always requires a file path to save the result as a Parquet file.
    If the query is not correct, an error message will be returned.
    If an error is returned, rewrite the query, check the query, and try again.
    """
    args_schema: Type[BaseModel] = QuerySQL2ParquetToolInput

    def _run(
        self,
        query: str,
        path: str,
        run_manager: Optional[CallbackManagerForToolRun] = None,
    ) -> Union[str, Sequence[Dict[str, Any]], Result]:
        """Execute the query, return the results and save to Parquet file."""
        try:
            with self.db.engine.connect() as conn:
                df = pd.read_sql_query(query, conn)
                df.to_parquet(path, index=False)
                n_rows = df.shape[0]
                if n_rows > self.max_rows:
                    return f'Sample last {self.max_rows} out of {n_rows} rows:\n' + df.tail(self.max_rows).to_markdown(
                        **table_formatting_dict
                    )
                return df.to_markdown(**table_formatting_dict)
        except Exception as e:
            return f'Error executing query: {str(e)}'
