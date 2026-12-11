#!/bin/bash
# Használat: ./deploy.sh DOCKERHUB_USER
# Pl.:       ./deploy.sh johndoe

set -e

USER=${1:?Adj meg egy Docker Hub felhasználónevet: ./deploy.sh FELHASZNALO}

echo "==> Build backend..."
docker build -t "$USER/todo-backend:1.0" ./backend

echo "==> Build frontend..."
docker build -t "$USER/todo-frontend:1.0" ./frontend

echo "==> Push images..."
docker push "$USER/todo-backend:1.0"
docker push "$USER/todo-frontend:1.0"

echo "==> stack.yml frissítése..."
sed -i "s|image: todo-backend:1.0|image: $USER/todo-backend:1.0|" stack.yml
sed -i "s|image: todo-frontend:1.0|image: $USER/todo-frontend:1.0|" stack.yml

echo "==> Swarm init (ha szükséges)..."
docker swarm init 2>/dev/null || true

echo "==> Stack deploy..."
docker stack deploy -c stack.yml todo

echo ""
echo "Készen! Ellenőrzés:"
docker stack services todo
