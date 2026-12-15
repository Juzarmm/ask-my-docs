# Docker Basics

Docker packages an application together with everything it needs to run. The package is called an image, and a running copy of an image is called a container. Containers solve the "it works on my machine" problem because the same image runs the same way on a laptop and on a server.

## Images and layers

An image is built from a Dockerfile. Each instruction in the Dockerfile creates a read-only layer. Layers are cached, so a rebuild only repeats the steps that changed. Put the steps that change rarely, such as installing dependencies, before the steps that change often, such as copying source code. This makes rebuilds fast.

A container is a running image with a small writable layer on top. When the container is removed, changes in that layer are lost unless you use a volume.

## Dockerfile basics

A typical Dockerfile for a Python app starts with `FROM python:3.12-slim` to choose the base image. `WORKDIR /app` sets the working folder inside the image. `COPY requirements.txt .` copies one file in. `RUN pip install -r requirements.txt` runs a command during the build. Then `COPY . .` adds the source code, and `CMD ["python", "app.py"]` sets the command that starts the container.

Keep images small. Use a slim base image, and add a `.dockerignore` file so that `.git`, `.venv`, and test data do not get copied into the image.

## Ports and volumes

Containers have their own network. The `-p 8000:8000` flag publishes port 8000 inside the container to port 8000 on the host, so a browser can reach a web server. The left number is the host port and the right number is the container port.

A volume is storage that lives outside the container. The `-v mydata:/data` flag mounts a volume at `/data`. Volumes keep database files when a container is replaced. They are also how you share a folder from the host with the container.

## Docker Compose

Docker Compose describes several containers in one `compose.yaml` file. For example, a web service and a database can start together with `docker compose up`. Compose creates a network so the services can reach each other by name, such as `db`. It is the easiest way to run a local development stack.
