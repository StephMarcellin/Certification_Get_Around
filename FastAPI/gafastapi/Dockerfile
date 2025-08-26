# Utilisez une image Python de base
FROM python:3.11-slim

# Installez les outils système
RUN apt-get update && apt-get install -y \
    nano \
    unzip \
    curl \
    build-essential \
    gfortran \
    && apt-get clean  

# Créez et passez à un utilisateur non-root
RUN useradd -m -u 1000 user
USER user

# Définissez les variables d'environnement et le répertoire de travail
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH
WORKDIR $HOME/app

# Copiez le fichier requirements.txt et installez les dépendances
COPY --chown=user requirements.txt .
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Copiez le reste du code de l'application
COPY --chown=user . .

# Exposez le port par défaut de Hugging Face Spaces
EXPOSE 7860


# Démarrez l'application FastAPI en écoutant sur le bon port
CMD uvicorn app:app --host 0.0.0.0 --port 7860