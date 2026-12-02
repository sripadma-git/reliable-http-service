# Use the official slim Python image to keep the runtime image compact.
FROM python:3.13-slim

# Give the non-root user a writable home for Gunicorn's control socket, keep
# Python output visible in container logs, and avoid writing bytecode files.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/home/app

# Place the application and its dependencies under a predictable directory.
WORKDIR /app

# Create a writable home before dropping privileges.
RUN mkdir -p /home/app && chown 10001:10001 /home/app

# Install dependencies before copying source so Docker can cache this layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only the application package and make it readable by the unprivileged user.
COPY --chown=10001:10001 app ./app

# Run the service without root privileges inside the container.
USER 10001:10001

# Document the port Gunicorn listens on at runtime.
EXPOSE 5000

# Use Gunicorn as the production WSGI server and send logs to container output.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--access-logfile", "-", "--error-logfile", "-", "app.main:app"]
