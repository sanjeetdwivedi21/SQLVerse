# Deployment Guide

## Local Setup

### 1. Prerequisites

- Python 3.11+
- Git
- Google Gemini API key

### 2. Clone the Repository

Clone the SQLVerse GitHub repository and navigate to its directory.

    git clone YOUR_GITHUB_REPOSITORY_URL
    cd SQLVerse

### 3. Create a Virtual Environment

    python -m venv .venv

Activate it on Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

### 4. Install Dependencies

    python -m pip install -r requirements.txt

### 5. Configure Environment Variables

Create a local `.env` file and configure the required Gemini API key and model.

Example configuration:

    GEMINI_API_KEY=your_api_key
    GEMINI_MODEL=gemini-3.5-flash

Never commit `.env` or expose API keys.

### 6. Database Setup

SQLVerse requires the SQLite database generated from the Brazilian Olist E-Commerce dataset.

The database is excluded from Git. Follow the dataset preparation instructions in `data/README.md` and use the project's ingestion workflow to create `data/olist.sqlite`.

### 7. Run the Application

    streamlit run app.py

The application will open in your browser.

## Streamlit Community Cloud

Deployment considerations:

1. Push the project source code to GitHub.
2. Connect the repository to Streamlit Community Cloud.
3. Configure `app.py` as the application entry point.
4. Configure the Gemini API key and model in the deployment secrets/environment settings.
5. Provision the SQLite database using a deployment-compatible approach.

### Database Provisioning

The SQLite database is intentionally excluded from Git because of its size.

A deployment must provision the database separately. Possible approaches include:

- Downloading the database from secure external storage during deployment.
- Using a controlled dataset provisioning workflow.
- Using an appropriate external database service if the application is migrated.

The deployed application must not rely on an unavailable local database file.

## Security Checklist

- Never commit API keys.
- Keep `.env` out of Git.
- Keep database files and raw dataset files out of Git.
- Use hosting secrets for credentials.
- Preserve SQL validation and read-only execution safeguards.

## Deployment Status

Local development and application functionality have been tested.

Cloud deployment and database provisioning must be verified separately before claiming production deployment.
