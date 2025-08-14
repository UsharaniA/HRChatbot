FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
ENV PORT=7860 HOST=0.0.0.0
EXPOSE 7860
CMD ["python", "app.py"]
