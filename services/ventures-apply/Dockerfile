# The Ventures application endpoint. Standard library only: nothing to install.
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PORT=8080
RUN useradd --system --uid 10001 --no-create-home app
WORKDIR /srv
COPY app.py .
USER 10001
EXPOSE 8080
CMD ["python", "-I", "app.py"]
