@'
# SQLVerse Architecture

## Application Flow

User Business Question
-> Streamlit UI
-> Schema Retrieval
-> Gemini SQL Generation
-> SQLGlot Validation
-> Read-Only SQLite Execution
-> Pandas DataFrame
-> SQL Explanation
-> Chart Generation
-> Business Insights
-> AI-Generated Business Answer

## Core Components

### Frontend
- Streamlit-based interactive interface.
- Accepts business questions in natural language.
- Displays generated SQL, explanations, query results, visualizations, insights and AI summaries.

### Schema Intelligence
- Reads SQLite database schema dynamically.
- Retrieves table and column information.
- Supplies table relationships and business rules to the SQL generation prompt.

### SQL Generation
- Uses Google Gemini through the Google GenAI SDK.
- Generates SQL based on the user question and database schema.
- Prompt instructions enforce query boundaries and business rules.

### SQL Validation and Security
- SQLGlot-based SQL parsing and validation.
- Restricts queries to supported read-only query patterns.
- Uses table allowlisting and query validation.
- Prevents write and administrative SQL operations.

### Database Execution
- Executes validated queries against SQLite.
- Uses read-only connections.
- Applies execution safeguards, query timeouts and row limits.
- Returns results as Pandas DataFrames.

### Analytics
- Automatically selects chart types based on query results.
- Generates rule-based business insights.
- Explains generated SQL queries using SQLGlot.

### AI Answer Generation
- Uses the business question, executed SQL and query results.
- Generates concise business-friendly answers.
- Grounds summaries in the supplied query results.

## Technology Stack

- Python
- Streamlit
- Google Gemini / Google GenAI SDK
- SQLite
- SQLGlot
- Pandas
- Plotly
- SQLAlchemy
- Pytest

## Project Structure

- `app.py`: Streamlit application entry point.
- `agent/`: Schema retrieval, prompts, SQL generation and AI answers.
- `database/`: Database utilities, SQL validation, execution and schema intelligence.
- `analytics/`: Chart generation, insights and SQL explanation.
- `data/`: Dataset documentation and database assets.
- `evaluation/`: SQL benchmark and evaluation utilities.
- `scripts/`: Utility and integration scripts.
- `tests/`: Automated tests.
- `utils/`: Shared utilities.
- `docs/`: Architecture, testing, deployment and project documentation.

## Security Boundaries

- Generated SQL is treated as untrusted input.
- SQL validation is required before query execution.
- Database execution is read-only.
- Query execution safeguards restrict resource usage.
- API keys are stored in environment variables or hosting secrets.
- Secrets and database files must not be committed to Git.
- AI-generated answers use the supplied query results as their data source.

## Dataset and Business Rules

SQLVerse uses the Brazilian Olist E-Commerce dataset.

- Revenue analysis uses item price (`order_items.price`) unless otherwise explicitly defined.
- Shipping charges are not included in this revenue definition.
- Joining payment records can introduce aggregation fan-out.
- Order statuses and timestamps require appropriate filtering.
- Category translations are available through the translation table.

## Current Scope

SQLVerse supports natural-language-to-SQL analytics, SQL validation, read-only execution, result tables, charts, business insights, AI-generated answers and SQL explanations.

The application is an educational and portfolio analytics project using historical data, not a real-time business intelligence system.
'@ | Set-Content docs/ARCHITECTURE.md -Encoding utf8