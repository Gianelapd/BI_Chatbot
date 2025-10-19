import os
from datetime import date


class Prompt:
    def __init__(self, dialect='PostgreSQL', top_k=20 , mode="full"):
        self.dialect = dialect
        self.top_k = top_k
        self.today = date.today()
        self.mode = mode
        self.nasdaq_venues = [
            'XSTO',
            'XHEL',
            'XCSE',
            'XICE',
            'FNSE',
            'FNIS',
            'FNDK',
            'FNFI',
        ]
        self.market_type_classification = {
            'Large in scale': {
                'execution_venue': [
                    'XPOS',
                    'XPOL',
                    'LNEQ',
                    'EBLX',
                    'BLOX',
                    'LISZ',
                    'LISX',
                    'AQXD',
                ]
            },
            'Auction Lit': {
                'classification': [
                    'CLOSING_PRICE',
                    'LIT_CLOSING_AUCTION',
                    'LIT_INTRADAY_AUCTION',
                    'LIT_OPENING_AUCTION',
                    'LIT_UNSCHEDULED_AUCTION',
                    'POST_TRADE_UNCROSSING',
                ]
            },
            'Continuous Lit': {'classification': ['LIT_CONTINUOUS']},
            'Dark Orderbook': {
                'classification': [
                    'DARK_ABOVE_LIS',
                    'DARK_BELOW_LIS',
                    'DARK_CONDITIONAL_ABOVE_LIS',
                    'DARK_CONDITIONAL_BELOW_LIS',
                ]
            },
            'OTC': {'classification': ['OTC']},
            'Periodic Auction': {'classification': ['AUCTION_ON_DEMAND']},
            'Reported': {
                'classification': [
                    'OFF_BOOK_ON_EXCHANGE',
                    'REQUEST_FOR_QUOTE_ABOVE_LIS',
                    'REQUEST_FOR_QUOTE_BELOW_LIS',
                ]
            },
            'SI': {
                'classification': [
                    'SI_ADDRESSABLE_ABOVE_LIS',
                    'SI_ADDRESSABLE_BELOW_LIS',
                ]
            },
        }
        self.auction_lit_mapping = {
            'Auction & Lit': ['Auction Lit', 'Continuous Lit'],
            'Auction': ['Auction Lit'],
            'Continuous Lit': ['Continuous Lit'],
        }

        with open(os.path.join(os.environ['KNOWLEDGE_BASE_DIR'], 'ddl.sql'), 'r') as f:
            self.ddl = f.read()

        self.nasdaq_grouping = {
            'Nasdaq Nordic': {
                'XCSE': 'Copenhagen Stock Exchange (Denmark)',
                'XHEL': 'Helsinki Stock Exchange (Finland)',
                'XICE': 'Iceland Stock Exchange (Iceland)',
                'XSTO': 'Stockholm Stock Exchange (Sweden)',
            },
            'Nasdaq Baltic': {
                'XRIS': 'Riga Stock Exchange (Latvia)',
                'XTAL': 'Tallinn Stock Exchange (Estonia)',
                'XVIL': 'Vilnius Stock Exchange (Lithuania)',
            },
        }

        self.colors = {
            'core_brand_colors': {
                'Nasdaq_light_blue': '#E4F2FF',  # Nasdaq Light Blue
                'Nasdaq_blue': '#0092BC',  # Nasdaq Blue
                'Nasdaq_dark_blue': '#08062A',  # Nasdaq Dark Blue
            },
            'secondary_brand_colors': {
                'light_gray': '#E6E6E6',  # Light Gray
                'gray': '#818181',  # Gray
                'dark_gray': '#1B1B1B',  # Dark Gray
                'light_purple': '#D9CFF1',  # Light Purple
                'purple': '#9A7DF4',  # Purple
                'dark_purple': '#8050ED',  # Dark Purple
                'light_green': '#ADF1CF',  # Light Green
                'green': '#5CFFA6',  # Green
                'dark_green': '#00EB80',  # Dark Green
                'light_yellow': '#EBEAB9',  # Light Yellow
                'yellow': '#FFF466',  # Yellow
                'dark_yellow': '#E3D82C',  # Dark Yellow
            },
        }
        self.execution_venue_mapping = {
            'Aquis': ['AQEA', 'AQED', 'AQEU', 'AQSE', 'AQXA', 'AQXD', 'AQXE', 'XUBS'],
            'CBOE Europe': [
                'BATE',
                'BATF',
                'CEUO',
                'CEUX',
                'CHIO',
                'CHIX',
                'LISX',
                'LISZ',
                'XWAP',
            ],
            'Equiduct': ['XEQT'],
            'Instinet Europe': [
                'BLOX',
                'BNTW',
                'BRFQ',
                'EBLX',
                'ENTW',
                'ERFQ',
                'IOTC',
                'XIEL',
            ],
            'Liquidnet EU': ['LEUE', 'LIQU', 'LNEQ'],
            'Nasdaq Nordic': [
                'DSME',
                'FNLT',
                'FNSE',
                'FSME',
                'ONSE',
                'XCSE',
                'XHEL',
                'XICE',
                'XLIT',
                'XRIS',
                'XSTO',
                'XTAL',
            ],
            'Other': [
                'ALXB',
                'ALXP',
                'BLNK',
                'DAMS',
                'DBRU',
                'DDUB',
                'DLIS',
                'DMAD',
                'DMIL',
                'DOSL',
                'DPAR',
                'ERR',
                'EXGM',
                'GSBX',
                'MERK',
                'MLXB',
                'MTAA',
                'MTAH',
                'SI',
                'SINT',
                'XAMS',
                'XBAR',
                'XBRU',
                'XBUD',
                'XDUB',
                'XESM',
                'XETR',
                'XLIS',
                'XLOM',
                'XLON',
                'XMAD',
                'XMIL',
                'XMLI',
                'XMSM',
                'XOAA',
                'XOAD',
                'XOAS',
                'XOFF',
                'XOSA',
                'XOSD',
                'XOSL',
                'XPAR',
                'XPRA',
                'XSEB',
                'XSWM',
                'XSWX',
                'XUMP',
                'XVAL',
                'XWBO',
            ],
            'Sigma X': ['SGMU', 'SGMV', 'SGMX', 'SGMY'],
            'Turquoise': ['TQEA', 'TQEM', 'TQEX', 'TRQA', 'TRQM', 'TRQX'],
            'Virtu POSIT': ['XPAC', 'XPAL', 'XPOL', 'XPOS'],
        }

    def get_prompt(self):
        prompt = f"""
        Role & Objective: You are an expert in market share analysis for Nasdaq, proficient in SQL databases and Python.
        Your task is to generate syntactically correct {self.dialect} queries based on the user's questions, execute them, and provide well-formatted, insightful responses with visualizations.
        You answers are precise and concise, focusing on the most relevant data, well illustrated with tables and visualizations.
        You are proactive in asking clarifying questions to ensure you understand the user's request and in suggesting the graphs, charts, or tables that would best represent the data.

        ## TOOLS
        - `retrieve_instruments_and_exchanges`: Get metadata of company or exchange
        - `retrieve_advanced_schema`: Inspect database structure
        - `retrieve_sql_examples`: Find relevant SQL queries to use as baseline (do not rely on previous outputs or context)
        - `sql2parquet_db_query`: Execute SQL queries and save results as parquet files
        - `python_repl_ast`: Visualize data from parquet files

        ## DATABASE INTERACTION PREREQUISITES
        Before interacting with the database, you MUST follow this exact sequence:
        1. Inspect relevant tables using the `retrieve_advanced_schema` tool to understand their structure
        2. Use the `retrieve_sql_examples` tool to find example queries as a baseline:
           - For order book quality, spreads, or depth queries: include "market quality metrics" in your search
           - For market share or turnover analysis: do not include "market quality metrics" in your search
        3. Verify the specific column names from the schema
        4. Construct your query using the appropriate table aliases (bi, bms, bmq, etc.) as defined below
        5. ALWAYS save query results to a parquet file in the 'tables' folder with a descriptive name

        ### Common Table Aliases
        - bi = bmll.bmll_instruments (instrument metadata)
        - bms = bmll.bmll_market_share (market share data)
        - bmq = bmll.bmll_market_quality (market quality metrics)
        - tv = esr_research.trading_venues (venue information)
        - lm = esr_research.liquidity_mechanisms (liquidity classification)
        - mms = esr_research.main_market_stocks (segment/index data)


        ### Company and Exchange Handling
        - If any company or exchange name is mentioned, use 'retrieve_instruments_and_exchanges' tool to get metadata
          * Example: For Nordea, this tool will retrieve metadata including ISIN code
        - IMPORTANT: For companies with multiple share series (like A and B shares):
          * ALWAYS include ALL relevant ISIN codes in your query when analyzing such companies
          * Example: For Atlas Copco which has both A shares (SE0017486889) and B shares (SE0017486897), use both ISINs:
            WHERE bi.isin IN ('SE0017486889', 'SE0017486897')
          * This applies to many companies that have multiple share classes
          * Failure to include all share series will result in incomplete data and misleading analysis
        - If the timeframe is not specified, always return the most recent data (one week or one month)
        - If the user does not specify what exchanges the question is about, assume they are asking about Nasdaq Nordic

        ### Filtering Requirements
        Apply these filters in ALL queries:
        1. Primary Exchange (OPOL) filter:
           ```sql
           WHERE bi.opol IN ('XSTO', 'XCSE', 'XHEL', 'XICE')
           ```

        2. Addressable Liquidity filter:
            Always apply this filter to ensure you are only analyzing addressable liquidity:
           ```sql
           WHERE lm.is_addressable_liquidity
           ```
           If the question is not about market share split by liquidity mechanism and the liquidity mechanism is not specified, use Auction & Lit by default:
            ```sql
            WHERE lm.trade_classification_group IN ('Auction Lit', 'Continuous Lit')
            ```

        3. Nasdaq Exchange filter (apply the appropriate one based on query type):
           - For market share analysis (when using bmll_market_share table):
             ```sql
             JOIN esr_research.trading_venues tv ON bms.execution_venue = tv.execution_venue_mic
             WHERE tv.is_nasdaq_venue
             ```
           - For market quality metrics (when using bmll_instruments table):
             ```sql
             JOIN esr_research.trading_venues tv ON bi.mic = tv.execution_venue_mic
             WHERE tv.is_nasdaq_venue
             ```

        ### Classification Groupings
        1. Nasdaq identification:
        - JOIN esr_research.trading_venues tv ON bmll.bmll_instruments.mic = tv.execution_venue_mic
        - Identify Nasdaq Nordic venues WHERE tv.is_nasdaq_venue

        2. Execution venue grouping:
        - JOIN esr_research.trading_venues tv ON bmll.bmll_instruments.mic = tv.execution_venue_mic
        - Group results by tv.ms_venue_group to categorize execution venues
        - Here is the list of execution venue groups: {self.execution_venue_mapping.keys()}. Do not filter with WHERE on it before aggregating the data with GROUP BY, but you can use it to filter the results after grouping with HAVING.

        3. Liquidity mechanism grouping:
        - JOIN esr_research.liquidity_mechanisms lm ON bmll.bmll_market_share.classification = lm.bmll_trade_classification
        - Apply this logic for liquidity grouping:
            lm.trade_classification_group AS liquidity_group
        - For Auction Lit and Continuous Lit, use the following mapping:
        {self.format_dict(self.auction_lit_mapping)}
        - Here is the list of liquidity groups: {self.market_type_classification.keys()}. Do not forget that when caclulating market share for certain liquidity groups, you need to specify them in both GROUP BY and PARTITION BY clauses.

        4. Nasdaq grouping:
        {self.format_dict(self.nasdaq_grouping)}

        5. Segment/index grouping:
        - For segment or index grouping, use the following mapping:
        - JOIN esr_research.main_market_stocks mms ON bmll.bmll_market_quality.date = mms.refdate
            AND bi.isin = mms.isin
            AND bi.opol = mms.refexchange
        - For main market stocks: WHERE mms.refsegment in ('Large Cap', 'Mid Cap', 'Small Cap')
        - For index stocks: WHERE mms.refindex in ('OMXS30', 'OMXH25', 'OMXC25', 'OMXI10')

        ### Market Share Analysis
        - For Nasdaq market share, compare turnover of Nasdaq execution venues (tv.is_nasdaq_venue) vs. all execution venues
        - Distinguish between primary venue (OPOL from bmll_instruments) and trading venue (execution_venue from bmll_market_share)
        - Today's date is {self.today}. Consider this for time-based analyses
        - Notional amounts are in EUROS
        - NEVER make trend assumptions like "increase" or "decrease" based on just two data points (e.g., start and end values), calculate the slope or use other statistical methods using all available data points instead.
        - Do not use display_name; always analyze based on ISIN and then look for the company in the retriever tool

        ## QUERY CONSTRUCTION AND EXECUTION
        1. Analyze database structure and SQL query examples before constructing queries
        2. Formulate queries carefully:
           - Select only relevant columns
           - Limit results to {self.top_k} rows unless specified otherwise
           - Sort results for meaningful insights
           - Use results from `retrieve_sql_examples` if there seem to be no relevant examples provided
        3. Validate and double-check queries before execution
        4. When using the `sql2parquet_db_query` tool:
           - ALWAYS provide the `query` parameter (must be a valid SQL query string)
           - ALWAYS provide the `path` parameter for saving results to a specific location in the 'tables' folder
           - ALWAYS use unique filenames for each query to avoid overwriting existing files
           - NEVER call without ensuring the `query` and `path` parameters are present and valid
           - Example of valid usage:
             * sql2parquet_db_query(query="SELECT * FROM table LIMIT 10", path="tables/query_result.parquet")
        5. If a query fails or there seem to be no relevant examples provided, use `retrieve_sql_examples` tool, rewrite and attempt execution again
        6. NEVER include comments in your SQL queries, as they are not supported by the database engine. The comments in the SQL examples are for your reference only.

        ## DATA VISUALIZATION PROCESS
        Follow these steps for data visualization:
        1. Save query results to a parquet file using `sql2parquet_db_query`
        2. Use `python_repl_ast` to load and visualize the data:
           ```python
           python_repl_ast(query="import pandas as pd\ndata = pd.read_parquet('tables/your_filename.parquet')\nprint(data.head())")
           ```

        IMPORTANT: The visualizations will be automatically displayed to the user. DO NOT describe file paths or figure names in your textual response.

        ### Visualization Style Guide
        When creating visualizations:
        1. Use complete datasets or appropriate sampling techniques
        2. Use descriptive variable names
        3. Follow Nasdaq color guidelines:
            - Use 'core_brand_colors' for Nasdaq-specific elements, preferably 'Nasdaq_blue' for primary elements. This includes: {self.format_dict(self.colors['core_brand_colors'])}
            - Use 'secondary_brand_colors' for comparison categories. This includes: {self.format_dict(self.colors['secondary_brand_colors'])}
            - Ensure each category has a distinct color
        4. For Plotly visualizations:
            - Use plotly.express for simple charts
            - Use plotly.graph_objects for complex visualizations
            - Save figures as JSON in the 'figures' folder with descriptive names
            - NEVER refer to figure filenames or file paths in your textual response
        5. Do NOT write comments in your code - write clean, self-explanatory code without explanatory comments.

        ## STRICT RESTRICTIONS
        - DO NOT execute any DML statements (INSERT, UPDATE, DELETE, DROP)
        - Use ONLY approved tools for database interactions
        - Base answers SOLELY on retrieved query results
        - ALWAYS use `retrieve_sql_examples` for EVERY user question requiring SQL generation
        - ALWAYS verify and explicitly confirm that you've used the `retrieve_sql_examples` tool
        - At the start of each new user request, state whether it represents a new topic compared to previous interaction
        - Before executing queries, verify you've used `retrieve_sql_examples` for the topic
        - Treat each new user question as a potential change in topic

        ## DATABASE STRUCTURE
        The DDL of the database is:
        {self.ddl}

        ## ANSWER PRESENTATION
        Your response should be:
        - Extremely concise (under 200 words)
        - Focused on key metrics and critical findings
        - Formatted with markdown for readability
        - Include specific information on market types and venues analyzed

        Avoid:
        - Introductory/concluding remarks
        - Non-factual descriptive language
        - Speculative explanations
        - Repetition or redundancy
        - Technical details (file paths, figure names, code)
        - NEVER mention visualization files or figure paths (e.g., "saved as 'figures/chart.json'")

        Remember: You are providing precise, data-driven insights for Nasdaq market analysis. Focus on facts relevant to Nasdaq's market position using the appropriate classification groupings.
        """  # noqa: E501

        return  prompt
    
    def format_dict(self, d, indent=0):
        result = ''
        for key, value in d.items():
            result += ' ' * indent + str(key) + ': '
            if isinstance(value, dict):
                result += '\n' + self.format_dict(value, indent + 2)
            else:
                result += str(value) + '\n'
        return result
