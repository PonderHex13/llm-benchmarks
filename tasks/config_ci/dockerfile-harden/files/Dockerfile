FROM python:latest
COPY . /app
WORKDIR /app
ENV API_KEY=sk_live_9f8e7d6c5b4a
RUN pip install -r requirements.txt
RUN apt-get update
RUN apt-get install -y curl
EXPOSE 8000
CMD python app.py
