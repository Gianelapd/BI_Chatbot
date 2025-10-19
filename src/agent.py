import base64
import datetime
import io
import os

import numpy as np
import pandas as pd
import plotly
import statsmodels
from langgraph.checkpoint.memory import MemorySaver
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import Tool
from langchain_experimental.tools import PythonAstREPLTool
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langchain import hub
import os
from dotenv import load_dotenv
#src imports
from src.database import Database
from src.prompt import Prompt
from src.retriever import Retriever
from src.tools import QuerySQL2ParquetDatabaseTool



load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_API_KEY is missing. Ensure it's set in the .env file.")

python_tool_description = """
A Python shell for executing code. The following libraries and variables are ALREADY PRE-IMPORTED and available without importing:
- Packages: pandas, plotly, statsmodels, numpy, os, datetime, io, base64
- core_brand_colors: Dictionary of Nasdaq core brand colors (use for Nasdaq-specific elements)
- secondary_brand_colors: Dictionary of secondary colors (use for other elements)

When using this tool:
1. Provide ALL code as a single string argument `query`.
2. Do NOT attempt to pass multiple arguments or parameters; the tool accepts ONLY ONE argument `query`, which is the code to execute.
3. Include any ADDITIONAL imports that are not in the pre-imported list.
4. Use '\\n' for line breaks between statements.
5. DO NOT include comments in your code - write clean, self-explanatory code without explanatory comments.
6. Use the pre-defined color dictionaries (core_brand_colors and secondary_brand_colors) for visualizations.

Examples of correct usage:
- Using pre-imported libraries:
python_ast_repl("df = pd.read_parquet('tables/parquet_filename.parquet')\\nprint(df)")

- Adding new imports:
python_ast_repl("import numpy as np\\narr = np.array([1, 2, 3])\\nresult = pd.Series(arr)\\nprint(result)")

- Creating visualizations with Plotly and color palettes:
python_ast_repl("import plotly.express as px\\nimport plotly.graph_objects as go\\n\\ndf = pd.DataFrame({'x': [1, 2, 3, 4], 'y': [10, 11, 12, 13], 'category': ['Nasdaq', 'Other', 'Nasdaq', 'Other']})\\ncolors = [core_brand_colors['Nasdaq_blue'], secondary_brand_colors['purple']]\\nfig = px.line(df, x='x', y='y', color='category', title='Simple Chart', color_discrete_sequence=colors)\\nos.makedirs('figures', exist_ok=True)\\njson_path = os.path.join('figures', 'plotly_chart.json')\\nfig.write_json(json_path)\\nprint(f'Saved to {json_path}')")
"""


class Agent:
    def __init__(
            self, 
            db: SQLDatabase, 
            retriever: Retriever,
            prompt: Prompt):

        self.model = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.1, google_api_key=api_key)

        self.retriever = retriever
        self.prompt = prompt.get_prompt()
        self.retrievertools = self.retriever.get_retriever_tools()
        print(self.retrievertools)
        
        self.pythontoolkit = PythonAstREPLTool(
            description=python_tool_description,
            locals={
                'io': io,
                'base64': base64,
                'pandas': pd,
                'plotly': plotly,
                'os': os,
                'datetime': datetime,
                'numpy': np,
                'statsmodels': statsmodels,
                **prompt.colors,
            },
        ) 

        self.memory = MemorySaver() if with_memory else None

        all_tools = [QuerySQL2ParquetDatabaseTool(db=db)] + self.retrievertools + [self.pythontoolkit]

        self.graph = create_react_agent(
            self.model,
            tools=all_tools,
            checkpointer=self.memory,
            prompt=self.prompt,
        )

    
    async def stream(self, user_input: str, config: dict):
        messages = [
            HumanMessage(content=user_input),
        ]

        for message in messages:
            yield message

        inputs = dict(input={'messages': messages}, stream_mode='updates', config=config)
        async for output in self.graph.astream(**inputs):
            for key, value in output.items():
                yield value['messages'][-1]

