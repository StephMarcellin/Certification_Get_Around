# Build from a LINUX lightweight version of Anaconda
FROM continuumio/miniconda3

# Update packages, install necessary tools, and clean up to reduce image size
RUN apt-get update \
    && apt-get install -y --no-install-recommends nano unzip curl \
    && rm -rf /var/lib/apt/lists/*

# Install AWS CLI and clean up temporary files in a single layer
RUN curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip" \
    && unzip awscliv2.zip \
    && ./aws/install \
    && rm -rf ./aws awscliv2.zip

# Create a non-root user and set up the working environment
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

# Set working directory
WORKDIR $HOME/app

# Copy application files and set ownership
COPY --chown=user . $HOME/app

# Copy and install Python dependencies from a requirements file
COPY --chown=user requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

EXPOSE 5000

# Launch the MLflow server on container startup

CMD mlflow server -p $PORT --host 0.0.0.0 --backend-store-uri $BACKEND_STORE_URI --default-artifact-root $ARTIFACT_STORE_URI