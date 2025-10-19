import os
import traceback
import pandas as pd
from src import Database, Retriever
from storage import S3Storage

knowledge_base_storage = S3Storage(
    s3_bucket=os.environ['S3_BUCKET'],
    s3_prefix=os.path.join(os.environ['S3_PREFIX'], os.environ['KNOWLEDGE_BASE_DIR']),
)

vectorstore_storage = S3Storage(
    s3_bucket=os.environ['S3_BUCKET'],
    s3_prefix=os.path.join(os.environ['S3_PREFIX'], os.environ['VECTORSTORE_DIR']),
)


def generate_bmll_instruments_and_markets():
    try:
        database = Database()
        engine = database.engine

        df_bmll_instruments = pd.read_sql(
            """
            SELECT
                bi.opol,
                bi.mic,
                bi.description,
                bi.display_name,
                bi.isin,
                bi.ticker
            FROM bmll.bmll_instruments bi
            WHERE bi.is_alive=true
                and bi.is_primary=true
            ORDER by bi.opol, bi.mic, bi.ticker
            """,
            con=engine,
        )

        knowledge_base_storage.save_file(
            file=df_bmll_instruments.to_json(orient='records', indent=4).encode('utf-8'), file_id='instruments.json'
        )

        df_opols = pd.read_sql(
            """
            select * from bmll.exchange_group
            """,
            con=engine,
        )

        knowledge_base_storage.save_file(
            file=df_opols.to_json(orient='records', indent=4).encode('utf-8'), file_id='opols.json'
        )

        df_trading_venues = pd.read_sql(
            """
            select * from esr_research.trading_venues
            """,
            con=engine,
        )

        knowledge_base_storage.save_file(
            file=df_trading_venues.to_json(orient='records', indent=4).encode('utf-8'), file_id='trading_venues.json'
        )

    except Exception as e:
        print(f'An error occurred: {e}')
        traceback.print_exc()


if __name__ == '__main__':
    generate_bmll_instruments_and_markets()
    retriever = Retriever(
        knowledge_base_storage=knowledge_base_storage,
        vectorstore_storage=vectorstore_storage,
    )
    retriever.create_index()
