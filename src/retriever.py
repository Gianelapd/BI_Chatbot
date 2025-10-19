import os
import tempfile
from typing import Any, Callable, List, Tuple

from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.tools import tool
from langchain_aws import BedrockEmbeddings
from langchain_community.document_loaders import DirectoryLoader, JSONLoader, TextLoader
from langchain_community.vectorstores import FAISS

from storage import BaseStorage


def tables_metadata_func(record: dict, metadata: dict) -> dict:
    metadata['table'] = record['table_name']
    return metadata


class Retriever:
    def __init__(self, knowledge_base_storage: BaseStorage, vectorstore_storage: BaseStorage):
        self.knowledge_base_storage = knowledge_base_storage
        self.vectorstore_storage = vectorstore_storage

        self.embeddings = BedrockEmbeddings(
            model_id=os.environ['EMBEDDINGS_ID'], credentials_profile_name=os.environ['AWS_AI_PROFILE_NAME']
        )
        self.vector_store = None

    def create_index(self):
        print('Creating new vector store')
        all_docs = self._load_schema() + self._load_sql_examples() + self._load_json_files()

        print('Constructing vector store')
        self.vector_store = FAISS.from_documents(all_docs, self.embeddings)
        self._save_vector_store()

    def _load_json_files(self) -> List[Document]:
        bmll_files = [
            'instruments.json',
            'opols.json',
            'trading_venues.json',
        ]
        all_docs = []
        for file in bmll_files:
            file_content = self.knowledge_base_storage.get_file(file).decode('utf-8')
            file_path = os.path.join(os.environ['KNOWLEDGE_BASE_DIR'], file)
            with open(file_path, 'w') as f:
                f.write(file_content)
            loader = JSONLoader(file_path=file_path, jq_schema='.[]', text_content=False)
            all_docs.extend(loader.load())
            os.remove(file_path)
        return all_docs

    def _load_schema(self) -> List[Document]:
        file = 'bmll_mschema.json'
        file_content = self.knowledge_base_storage.get_file(file).decode('utf-8')
        file_path = os.path.join(os.environ['KNOWLEDGE_BASE_DIR'], file)
        with open(file_path, 'w') as f:
            f.write(file_content)
        schema_loader = JSONLoader(
            file_path=file_path,
            jq_schema='.tables | to_entries[] | {table_name: .key, fields: .value.fields, comment: .value.comment}',
            text_content=False,
            metadata_func=tables_metadata_func,
        )
        docs = schema_loader.load()

        fk_loader = JSONLoader(
            file_path=file_path,
            jq_schema='.foreign_keys | to_entries[] | {foreign_keys: .value}',
            text_content=False,
        )
        foreign_keys_docs = fk_loader.load()
        os.remove(file_path)

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        return splitter.split_documents(docs) + foreign_keys_docs

    def _load_sql_examples(self) -> List[Document]:
        loader = DirectoryLoader(
            os.environ['SQL_QUERIES_DIR'],
            glob='*.sql',  # Load all SQL files
            show_progress=True,
            loader_cls=TextLoader,
        )
        docs = loader.load()
        return docs

    def _save_vector_store(self):
        with tempfile.TemporaryDirectory() as tmpdirname:
            self.vector_store.save_local(tmpdirname)
            for file_name in ['index.faiss', 'index.pkl']:
                with open(os.path.join(tmpdirname, file_name), 'rb') as f:
                    file_content = f.read()
                self.vectorstore_storage.save_file(file=file_content, file_id=file_name)
        print('Vector store saved')

    def refresh_sql_examples(self):
        print('Refreshing SQL examples in the vector store')
        self._remove_all_sql_examples()
        sql_docs = self._load_sql_examples()
        self.vector_store.add_documents(sql_docs)
        self._save_vector_store()

    def load_index(self, refresh_sql_examples: bool = False, local_vectorstore: bool = False):
        if self.vectorstore_storage.file_exists('index.faiss') and self.vectorstore_storage.file_exists('index.pkl'):
            if not local_vectorstore:
                with tempfile.TemporaryDirectory() as tmpdirname:
                    for file_name in ['index.faiss', 'index.pkl']:
                        with open(os.path.join(tmpdirname, file_name), 'wb') as f:
                            file_content = self.vectorstore_storage.get_file(file_name)
                            f.write(file_content)
                    self.vector_store = FAISS.load_local(
                        tmpdirname, self.embeddings, allow_dangerous_deserialization=True
                    )
            else:
                # Create vectorstore directory if it doesn't exist
                vectorstore_dir = os.environ.get('VECTORSTORE_DIR', 'vectorstore')
                if not os.path.exists(vectorstore_dir):
                    os.makedirs(vectorstore_dir)

                    # Download vector store files
                    for file_name in ['index.faiss', 'index.pkl']:
                        file_path = os.path.join(vectorstore_dir, file_name)
                        file_content = self.vectorstore_storage.get_file(file_name)
                        with open(file_path, 'wb') as f:
                            f.write(file_content)
                else:
                    print(f'WARNING: Using existing local vectorstore from {vectorstore_dir}')
                    print(
                        'WARNING: Local vectorstore is not updated from S3 and might not be up to date. '
                        f'Please delete {vectorstore_dir} folder to update it or set local_vectorstore to False.'
                    )

                # Load the vector store
                self.vector_store = FAISS.load_local(
                    vectorstore_dir, self.embeddings, allow_dangerous_deserialization=True
                )
                print(f'Vector store loaded from {vectorstore_dir}')

            if refresh_sql_examples:
                self.refresh_sql_examples()
        else:
            raise FileNotFoundError('Vector store files not found. Please create the index first using create_index().')


    def load_index(self, refresh_sql_examples: bool = False, local_vectorstore: bool = False):
        if self.vectorstore_storage.file_exists('index.faiss') and self.vectorstore_storage.file_exists('index.pkl'):
            if not local_vectorstore:
                with tempfile.TemporaryDirectory() as tmpdirname:
                    for file_name in ['index.faiss', 'index.pkl']:
                        with open(os.path.join(tmpdirname, file_name), 'wb') as f:
                            file_content = self.vectorstore_storage.get_file(file_name)
                            f.write(file_content)
                    self.vector_store = FAISS.load_local(
                        tmpdirname, self.embeddings, allow_dangerous_deserialization=True
                    )
            else:
                # Create vectorstore directory if it doesn't exist
                vectorstore_dir = os.environ.get('VECTORSTORE_DIR', 'vectorstore')
                if not os.path.exists(vectorstore_dir):
                    os.makedirs(vectorstore_dir)

                    # Download vector store files
                    for file_name in ['index.faiss', 'index.pkl']:
                        file_path = os.path.join(vectorstore_dir, file_name)
                        file_content = self.vectorstore_storage.get_file(file_name)
                        with open(file_path, 'wb') as f:
                            f.write(file_content)
                else:
                    print(f'WARNING: Using existing local vectorstore from {vectorstore_dir}')
                    print(
                        'WARNING: Local vectorstore is not updated from S3 and might not be up to date. '
                        f'Please delete {vectorstore_dir} folder to update it or set local_vectorstore to False.'
                    )

                # Load the vector store
                self.vector_store = FAISS.load_local(
                    vectorstore_dir, self.embeddings, allow_dangerous_deserialization=True
                )
                print(f'Vector store loaded from {vectorstore_dir}')

            if refresh_sql_examples:
                self.refresh_sql_examples()
        else:
            raise FileNotFoundError('Vector store files not found. Please create the index first using create_index().')


    def _remove_all_sql_examples(self):
        print('Removing all existing SQL examples from the vector store')
        all_docs = self.vector_store.docstore._dict.values()
        sql_ids = [doc.id for doc in all_docs if doc.metadata.get('source', '').endswith('.sql')]
        if sql_ids:
            self.vector_store.delete(sql_ids)
            print(f'Removed {len(sql_ids)} SQL examples from the vector store')
        else:
            print('No existing SQL examples found in the vector store')

    def _remove_all(self):
        print('Removing vector store')
        all_docs = self.vector_store.docstore._dict.values()
        sql_ids = [doc.id for doc in all_docs]
        if sql_ids:
            self.vector_store.delete(sql_ids)
            print(f'Removed {len(sql_ids)} entries from the vector store')
        else:
            print('No existing enties found in the vector store')

    def _similarity_search(self, query: str, k: int, filter_func) -> Tuple[str, List[Document]]:
        if self.vector_store is None:
            print('Vector store not initialized. Creating index...')
            self.create_index()

        if self.vector_store is None:
            # If still None after trying to create, return empty results
            print('Could not initialize vector store. Returning empty results.')
            return '', []

        retrieved_docs = self.vector_store.similarity_search(query, k=k, filter=filter_func)
        serialized = '\n\n'.join(f'Source: {doc.metadata}\nContent: {doc.page_content}' for doc in retrieved_docs)
        return serialized, retrieved_docs

    # RETRIEVAL METHODS

    def retrieve_instruments_and_exchanges(self, query: str) -> Tuple[str, List[Document]]:
        doc_names = ['instruments', 'opols', 'trading_venues']
        return self._similarity_search(
            query,
            k=int(os.environ['RETRIEVE_INSTRUMENTS_K']),
            filter_func=lambda x: any(name in x['source'] for name in doc_names),
        )

    def retrieve_advanced_schema(self, query: str) -> Tuple[str, List[Document]]:
        return self._similarity_search(
            query,
            k=int(os.environ['RETRIEVE_SCHEMA_K']),
            filter_func=lambda x: 'schema' in x['source'],
        )

    def retrieve_sql_examples(self, query: str) -> Tuple[str, List[Document]]:
        return self._similarity_search(
            query,
            k=int(os.environ['RETRIEVE_SQL_K']),
            filter_func=lambda x: x['source'].endswith('.sql'),
        )

    def get_retriever_tool(self):
        @tool(response_format='content_and_artifact')
        def retrieve_universal_tool(query: str) -> Tuple[str, Any]:
            """Use this tool to retrieve information from the knowledge base.
            This is particularly useful for finding example queries or templates
            that can be adapted for specific use cases.

            Args:
                query (str): The query to search for the information on the user's question.
                Provide the query on instruments, markets, schema and sample SQL queries information at once.

            Returns:
                Tuple[str, Any]: A tuple containing:
                    - str: Serialized content with structured information about the instruments.
                    - Any: Retrieved documents or additional data related to the query.
            """
            serialized, retrieved_docs = [], []

            # Define the type of each tool function to satisfy mypy
            retrieval_tools: List[Callable] = [
                self.retrieve_instruments_and_exchanges,
                self.retrieve_advanced_schema,
                self.retrieve_sql_examples,
            ]

            for retrieval_tool in retrieval_tools:
                # Each tool is a callable that returns a tuple of (str, List[Document])
                serialized_chunk, retrieved_docs_chunk = retrieval_tool(query)
                serialized.append(serialized_chunk)
                retrieved_docs.extend(retrieved_docs_chunk)
            return '\n\n'.join(serialized), retrieved_docs

        return retrieve_universal_tool

    # TOOLS
    def get_retriever_tools(self):
        @tool(response_format='content_and_artifact')
        def retrieve_instruments(query: str) -> Tuple[str, Any]:
            """Retrieves detailed information about financial instruments (e.g., stocks, bonds).

            Use this tool when you need to:
            1. Find the exact stock ISIN (International Securities Identification Number) for further analysis.
            3. Clarify ambiguous or incomplete instrument references in user queries.

            This tool is particularly useful when:
            - The query doesn't provide explicit stock symbols.
            - You need to confirm or expand on vague instrument references.
            - You require exchange-related information for a given instrument.

            Note: For queries specifically about listing_id or object_id,
            it's recommended to use SQL-related tools instead.

            Args:
                query (str): A search query describing the instrument information needed.
                            Can include partial names, descriptions, or any relevant keywords.

            Returns:
                Tuple[str, Any]: A tuple containing:
                    - str: Serialized content with structured information about the instruments.
                    - Any: Retrieved documents or additional data related to the query.

            Example usage:
                query = "Apple stock exchange information"
                serialized, docs = retrieve_instruments_and_exchanges(query)
                # serialized will contain structured data about Apple stock and its exchanges
                # docs will contain any additional relevant information retrieved
            """
            serialized, retrieved_docs = self.retrieve_instruments_and_exchanges(query)
            return serialized, retrieved_docs

        @tool(response_format='content_and_artifact')
        def retrieve_advanced_schema(query: str) -> Tuple[str, Any]:
            """Use this tool to retrieve detailed schema information, including descriptions of columns, examples, and other metadata.
            This is particularly useful for understanding the structure and purpose of tables and columns in the database.
            For a brief look into schema columns, use SQL-related tools instead.

            Args:
                query (str): The query to search for schema information.

            Returns:
                Tuple[str, Any]: A tuple containing:
                    - str: Serialized content with structured information about the schema.
                    - Any: Retrieved documents or additional data related to the query.
            """
            serialized, retrieved_docs = self.retrieve_advanced_schema(query)
            return serialized, retrieved_docs

        @tool(response_format='content_and_artifact')
        def retrieve_sql_examples(query: str) -> Tuple[str, Any]:
            """Use this tool to retrieve SQL queries from the knowledge base.
            This is particularly useful for finding example queries or templates that can be adapted for specific use cases.
            Important information to provide in the query includes:
            - Topic(-s): market quality metrics (or specific metric names), market share, turnover etc.
            - Filtering type(-s): on trading venue, liquidity mechanism, index, segment, main market, country, stock etc.
            - Aggregation type(-s): by trading venue, liquidity mechanism, index, segment, main market,, country, stock etc.
            - Time period: daily, weekly, monthly, quarterly, yearly etc.

            Args:
                query (str): The query to search for schema information.

            Returns:
                Tuple[str, Any]: A tuple containing:
                    - str: Serialized content with structured information with SQL query examples.
                    - Any: Retrieved documents or additional data related to the query.
            """
            serialized, retrieved_docs = self.retrieve_sql_examples(query)
            return serialized, retrieved_docs

        return [retrieve_instruments, retrieve_advanced_schema, retrieve_sql_examples]
