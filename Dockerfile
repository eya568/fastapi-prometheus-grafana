
# 1. Use Python 3.10 with Alpine Linux
FROM python:3.10-alpine

# 2. Define the working directory inside the container
WORKDIR /code

# 3. Copy the dependencies file
COPY requirements.txt .

# 4. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the FastAPI application
COPY ./app /code/app

# 6. Copy automated tests (needed for TP Task 10)
COPY ./tests /code/tests

# 7. Start the FastAPI application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
