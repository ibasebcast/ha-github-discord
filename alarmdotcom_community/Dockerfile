FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN pip install --no-cache-dir discord.py==2.6.4 aiohttp==3.14.5
COPY bot.py feeds.py settings.py ./
CMD ["python", "bot.py"]
