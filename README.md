📌 Project Status & Key Highlights

This project is not fully finished, but it already demonstrates some important aspects:

🔎 Web Scraping & Data Import:
The most relevant feature at this stage is the ability to launch the scraping process and verify that data is correctly imported into the Django Admin interface.

🎨 Frontend (work in progress):
The current frontend is minimal. I prepared a few API endpoints to allow the creation of a richer frontend using Nuxt.js later on.

🐳 Dockerized Architecture:
The project includes a Docker setup with:

Django

Celery

Flower (Celery monitoring)

PostgreSQL

Redis

⚙️ Asynchronous Processing with Celery:
The scraping process is handled within Celery tasks, making the system scalable and production-ready.

👉 Even though the project is unfinished, it highlights my ability to:

Set up a complete backend architecture with Docker.

Integrate Celery & Redis for background task management.

Work with scraping and data ingestion pipelines.

Prepare the foundations for a modern frontend integration (Nuxt.js).


# 📘 Project Installation & Usage Guide

## ⚙️ Requirements

- **Python 3.11.2**
- **pip** (Python package manager)
- **Redis** (see section [📦 Redis Installation](#-redis-installation))

---

## 🚀 Project Setup

1. Create a virtual environment:  
```bash
python -m venv .venv
```

2. Activate the virtual environment:

```bash
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 📂 Useful Commands

* Start the development server:

```bash
python manage.py runserver
```

* Create a new migration:

```bash
python manage.py makemigrations
```

* Apply migrations:

```bash
python manage.py migrate
```

---

## 🃏 Import TCG Data

1. Set your **API key** in `task.py`:
   👉 [Get an API key here](https://dev.pokemontcg.io/)

2. Start **Celery** with Flower:

```bash
celery -A TCG worker -l info
```

3. Import Pokémon cards:

```bash
docker exec -it <container_id> /bin/bash
python manage.py shell
```

   Inside the Python shell:

```python
from tcg.tasks import import_pokemon_cards
import_pokemon_cards.delay()
```

---

## 🗄️ Required Services

* **Redis** (for Celery):

```bash
redis-server
```

---

## 📦 Redis Installation

```bash
sudo apt update
sudo apt install redis-server   
sudo systemctl start redis  
sudo systemctl enable redis
```

Check if Redis is running:

```bash
redis-cli ping
```

(expected response: **PONG**)

