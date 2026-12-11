# Todo App – Docker Swarm Projektfeladat

## Architektúra

```
[Böngésző]
    |
    v
[Frontend – Nginx :8080]  ← 2 replika
    |  /api/ proxy
    v
[Backend – Flask API :5000]  ← 2 replika
    |
    v
[MongoDB :27017]  ← 1 replika + tartós volume
```

Minden szolgáltatás ugyanazon az **overlay hálózaton** (`todo_net`) kommunikál, névfeloldással. Csak a frontend portja van publikálva (8080).

## Előfeltételek

- Docker Engine (Linux vagy Windows WSL2)
- Docker Hub fiók (image push-hoz)
- Cloudflare `cloudflared` (opcionális, nyilvános URL-hez)

## Docker Compose – lokális futtatás (Swarm nélkül)

```bash
# Build + indítás
docker compose up --build -d

# Állapot
docker compose ps

# Logok
docker compose logs -f backend

# Leállítás
docker compose down
```

Az alkalmazás elérhető: `http://localhost:8080`

## Build és push

```bash
# Backend image build és push
docker build -t DOCKERHUB_USER/todo-backend:1.0 ./backend
docker push DOCKERHUB_USER/todo-backend:1.0

# Frontend image build és push
docker build -t DOCKERHUB_USER/todo-frontend:1.0 ./frontend
docker push DOCKERHUB_USER/todo-frontend:1.0
```

> A `stack.yml`-ben cseréld le a `todo-backend:1.0` és `todo-frontend:1.0` sorokat a saját `DOCKERHUB_USER/...` hivatkozásokra.

## Docker Swarm telepítés

```bash
# Swarm inicializálása (ha még nem fut)
docker swarm init

# Node-ok ellenőrzése
docker node ls

# Stack deploy
docker stack deploy -c stack.yml todo

# Állapot ellenőrzése
docker stack services todo
docker stack ps todo
```

## Tesztek

### Funkcionális teszt
Nyisd meg a böngészőben: `http://localhost:8080`  
Hozz létre egy feladatot, pipáld ki késznek, töröld – minden művelet az API-n és MongoDB-n megy át.

### Skálázás teszt
```bash
docker service scale todo_backend=3
docker stack services todo
# Ellenőrizd, hogy 3 replika fut
docker service scale todo_backend=2
```

### Hibatűrés teszt
```bash
# Egy backend konténer leállítása
docker ps | grep backend
docker stop <CONTAINER_ID>
# Swarm automatikusan újraindítja
docker stack ps todo
```

### Perzisztencia teszt
```bash
# MongoDB konténer újraindítása
docker service update --force todo_mongo
# Az adatok megmaradnak a volume-on
```

## Nyilvános elérhetőség – Cloudflare Quick Tunnel

```bash
# cloudflared telepítése után:
cloudflared tunnel --url http://localhost:8080
# A kapott URL-t add be a feladathoz
```

## Fájlstruktúra

```
todo-app/
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── index.html
│   ├── nginx.conf
│   └── Dockerfile
├── docker-compose.yml
├── stack.yml
├── deploy.sh
└── README.md
```

## Ismert korlátok

- Egynél több Swarm node esetén a MongoDB-nek NFS vagy más megosztott volume kell; egynodeos bemutatón a local driver elegendő.
- A `depends_on` Swarm alatt nem garantál sorrendet; a backend automatikusan újrapróbálkozik, ha a MongoDB még nem elérhető.
