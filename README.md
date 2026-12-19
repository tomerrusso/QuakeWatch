# QuakeWatch - Dockerized

Flask application that displays earthquake data, packaged as a Docker container.

## Prerequisites

- Docker
- Docker Compose

## Build the image

```bash
docker build -t quakewatch .
```

## Run with Docker

```bash
docker run -p 5002:5000 quakewatch
```

## Run with Docker Compose

```bash
docker compose up --build
```

Run in the background:

```bash
docker compose up -d --build
```

Stop and remove:

```bash
docker compose down
```

## Access the application

Open: http://localhost:5002

## Pull from Docker Hub

```bash
docker pull tomerusso/quakewatch:1.0
docker run -p 5002:5000 tomerusso/quakewatch:1.0
`````

