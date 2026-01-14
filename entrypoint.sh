#!/bin/bash

# Start the Backend API in the background (&)
echo "Starting FastAPI Backend..."
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 &

# Start the Frontend Dashboard in the foreground
echo "Starting Streamlit Dashboard..."
streamlit run src/dashboard/app.py --server.port 8501 --server.address 0.0.0.0