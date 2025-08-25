# Utilise une image Python comme base
FROM python:3.11-slim-buster

# Définir les variables d'environnement
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Met à jour les paquets et installe les dépendances nécessaires
RUN apt-get update \
    && apt-get install -y build-essential \
    && apt-get install -y libpq-dev \
    && apt-get install -y gettext \
    && apt-get install -y redis-server \
    && apt-get install -y npm \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Installe les dépendances Python
COPY requirements.txt /requirements.txt
RUN pip install -r /requirements.txt

# Copier le code source de l'application
COPY . /TCG
WORKDIR /TCG

