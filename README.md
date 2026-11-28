# SQLVerse

### Ask in English. Explore with SQL.

SQLVerse is an AI-powered Natural Language to SQL analytics platform that allows users to ask business questions in plain English and receive SQL queries, interactive visualizations, business insights, and AI-generated explanations.

Built using Python, Streamlit, SQLite, Gemini, SQLGlot, Pandas, and Plotly, SQLVerse simplifies database exploration by connecting natural-language questions with structured data analysis.

---

## Features

- **Natural Language to SQL:** Convert business questions written in plain English into SQL queries using Google Gemini.
- **Database Schema Intelligence:** Retrieve database tables, columns, relationships, and business rules to provide relevant context for SQL generation.
- **SQL Validation:** Validate generated queries using SQLGlot before execution.
- **Read-Only Query Execution:** Execute approved queries against SQLite with execution safeguards.
- **Interactive Visualizations:** Generate charts automatically using Plotly.
- **Business Insights:** Identify useful patterns, comparisons, and key metrics from query results.
- **AI-Powered Answers:** Generate business-friendly summaries based on executed SQL and returned data.
- **SQL Query Explanation:** Explain important parts of SQL queries using SQLGlot.
- **Automated Testing:** Test project components using pytest.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.11 |
| Frontend | Streamlit |
| AI / LLM | Google Gemini |
| Database | SQLite |
| SQL Parsing & Validation | SQLGlot |
| Data Processing | Pandas |
| Visualization | Plotly |
| Database Utilities | SQLAlchemy |
| Environment Management | python-dotenv |
| Testing | pytest |

## Project Architecture

```text
SQLVerse/
│
├── agent/
│   ├── answer_generator.py
│   ├── gemini_provider.py
│   ├── prompt.py
│   ├── schema_retriever.py
│   ├── sql_generator.py
│   ├── query_executor.py
│   └── sql_validator.py
│
├── analytics/
│   ├── chart_generator.py
│   ├── insights.py
│   └── query_explainer.py
│
├── config/
│   └── settings.py
│
├── data/
│   ├── raw/
│   └── README.md
│
├── database/
│   ├── connection.py
│   ├── executor.py
│   ├── intelligence.py
│   ├── loader.py
│   ├── schema.py
│   ├── schema_descriptions.json
│   ├── security.py
│   └── verify.py
│
├── docs/
├── evaluation/
├── scripts/
├── tests/
├── utils/
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Dataset

SQLVerse uses the **Brazilian E-Commerce Public Dataset by Olist**, available on Kaggle.

Dataset source:

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

The local SQLite database contains 9 tables and 1,550,922 records.

| Table | Records |
|---|---:|
| customers | 99,441 |
| orders | 99,441 |
| order_items | 112,650 |
| products | 32,951 |
| sellers | 3,095 |
| payments | 103,886 |
| reviews | 99,224 |
| geolocation | 1,000,163 |
| product_category_translation | 71 |
| **Total** | **1,550,922** |

The raw CSV files and generated SQLite database are excluded from Git because of their size.

See `data/README.md` for dataset preparation instructions.

## Installation and Setup

### 1. Clone the repository

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
cd SQLVerse
```

### 2. Create a virtual environment

```powershell
py -3.11 -m venv .venv
```

### 3. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Configure Gemini API

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash
```

Replace the placeholder with your own Gemini API key.

Never commit `.env` or expose your API key publicly.

### 6. Prepare the dataset

1. Download the Olist dataset from Kaggle.
2. Extract the CSV files.
3. Place the required CSV files inside `data/raw/`.
4. Generate the SQLite database using:

```powershell
python -m database.loader --raw-dir data/raw --db data/olist.sqlite
```

The loader validates required CSV files, imports data in chunks, and creates database indexes.

## Run the Application

Start SQLVerse using:

```powershell
streamlit run app.py
```

Streamlit will display the local application URL in the terminal.

## Testing

Run the complete automated test suite:

```powershell
python -m pytest -q
```

The project has a verified test result of **70 passing tests** in the current development environment.

## Security

SQLVerse includes safeguards for database query execution:

- SQL parsing and validation before execution.
- Restriction to supported read-only query patterns.
- Table access restrictions.
- SQLite read-only connection.
- Query execution timeout controls.
- Result row limits.
- Protection against multiple SQL statements and write operations.

Generated SQL is validated before it reaches the database executor.

## Limitations

- The project uses historical Olist e-commerce data, not live business transactions.
- SQL generation depends on the availability and configuration of the Gemini API.
- AI-generated answers are based on the query results supplied to the answer generator.
- Business metrics depend on the definitions and filtering rules used in each query.
- The application is an analytics and learning project, not a production financial reporting system.

## Future Improvements

- Query history and saved questions.
- More advanced evaluation and benchmarking.
- Improved chart recommendations.
- Enhanced SQL explanations.
- Deployment and production configuration.
- Additional database support.

## Project Purpose

SQLVerse demonstrates how natural-language processing, large language models, SQL validation, database intelligence, and data visualization can work together to make business analytics more accessible.

**Ask in English. Explore with SQL.**