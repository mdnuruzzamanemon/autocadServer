FROM python:3.11-slim

WORKDIR /app

# Copy server file
COPY server.py .

# Expose port 8000
EXPOSE 8000

# Run the server
CMD ["python", "server.py"]
