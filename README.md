# AI-Powered Skills Gap Analyzer

This tool analyzes the skills gap between engineering students and job requirements using AI.

## Features
-   **Profile Analysis**: Upload student profiles and job requirements.
-   **AI-Powered**: Uses OpenAI (optional) to analyze gaps and suggest learning paths.
-   **Mock Mode**: Works without an API key using sample data.
-   **Dashboard**: Interactive Streamlit interface.

## Setup

1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

2.  Run the application:
    ```bash
    streamlit run app.py
    ```

## Usage
1.  Open the app in your browser (usually http://localhost:8501).
2.  (Optional) Enter your OpenAI API Key in the sidebar for real AI analysis.
3.  Select a student profile and a job role.
4.  Click "Analyze Skills Gap".
