# 1. Base Image
FROM python:3.10-slim

# 2. Set working directory
WORKDIR /app

# 3. Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# 4. Copy Requirements
COPY requirements.txt .

# 5. Install Python Dependencies (Optimized for slow internet)
# Step A: Upgrade pip first
RUN pip install --no-cache-dir --upgrade pip

# Step B: Install TensorFlow ALONE with high timeout (The heavy part)
# If this succeeds once, Docker caches it forever.
RUN pip install --no-cache-dir --default-timeout=1000 tensorflow==2.16.2

# Step C: Install the rest of the libraries
RUN pip install --no-cache-dir --default-timeout=1000 -r requirements.txt

# Step D: Install Plotly
RUN pip install --no-cache-dir plotly

# 6. Copy the rest of the application
COPY . .

# 7. Expose ports
EXPOSE 8000
EXPOSE 8501

# 8. Permissions and Start
RUN chmod +x entrypoint.sh
CMD ["./entrypoint.sh"]