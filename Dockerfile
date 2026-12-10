FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
COPY data/ data/
RUN mkdir -p models logs && python src/main.py && python src/train_model.py
EXPOSE 5000
CMD ["python", "src/app.py"]
