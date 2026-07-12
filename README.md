# FastAPI Docker Guide

## Prerequisites

* Docker installed
* Docker Desktop (Windows/macOS) or Docker Engine (Linux)

Verify Docker installation:

```bash
docker --version
docker compose version
```

---

# Build Docker Image

Build the Docker image from the project root.

```bash
docker build -t fastapi-chatroom .
```

List available images:

```bash
docker images
```

---

# Run Docker Container

Run the application.

```bash
docker run -d \
  --name fastapi-chatroom \
  -p 8000:8000 \
  fastapi-chatroom
```

For Windows (single line):

```bash
docker run -d --name fastapi-chatroom -p 8000:8000 fastapi-chatroom
```

---

# Verify Running Containers

```bash
docker ps
```

View all containers:

```bash
docker ps -a
```

---

# View Logs

```bash
docker logs fastapi-chatroom
```

Live logs:

```bash
docker logs -f fastapi-chatroom
```

---

# Access FastAPI

API

```
http://localhost:8000
```

Swagger

```
http://localhost:8000/docs
```

ReDoc

```
http://localhost:8000/redoc
```

---

# Stop Container

```bash
docker stop fastapi-chatroom
```

---

# Start Existing Container

```bash
docker start fastapi-chatroom
```

---

# Restart Container

```bash
docker restart fastapi-chatroom
```

---

# Remove Container

```bash
docker rm -f fastapi-chatroom
```

---

# Remove Docker Image

```bash
docker rmi fastapi-chatroom
```

Force remove:

```bash
docker rmi -f fastapi-chatroom
```

---

# Execute Commands Inside Container

```bash
docker exec -it fastapi-chatroom bash
```

If `bash` is unavailable:

```bash
docker exec -it fastapi-chatroom sh
```

---

# Development Mode (Auto Reload)

Mount the local project into the container.

Linux/macOS:

```bash
docker run -d --name fastapi-chatroom -p 8000:8000 -v "$(pwd -W):/app" fastapi-chatroom
```

Windows PowerShell:

```powershell
docker run -d `
  --name fastapi-chatroom `
  -p 8000:8000 `
  -v ${PWD}:/app `
  fastapi-chatroom
```

Run Uvicorn with reload enabled:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

# Production Deployment

## Build Image

```bash
docker build -t fastapi-chatroom:latest .
```

## Stop Existing Container

```bash
docker stop fastapi-chatroom
```

## Remove Existing Container

```bash
docker rm fastapi-chatroom
```

## Run New Container

```bash
docker run -d \
  --name fastapi-chatroom \
  --restart unless-stopped \
  -p 8000:8000 \
  fastapi-chatroom:latest
```

---

# Rebuild After Code Changes

```bash
docker build -t fastapi-chatroom:latest .
docker rm -f fastapi-chatroom
docker run -d --name fastapi-chatroom -p 8000:8000 fastapi-chatroom:latest
```

---

# Useful Docker Commands

List Images

```bash
docker images
```

List Running Containers

```bash
docker ps
```

List All Containers

```bash
docker ps -a
```

Remove Unused Images

```bash
docker image prune
```

Remove Unused Containers

```bash
docker container prune
```

Remove Unused Volumes

```bash
docker volume prune
```

Remove Everything Unused

```bash
docker system prune -a
```



fastapi-chat-app/
│
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py
│   │       ├── sso.py
│   │       ├── users.py
│   │       ├── rooms.py
│   │       ├── messages.py
│   │       └── websocket.py
│   │
│   ├── config/
│   │   ├── settings.py
│   │   ├── database.py
│   │   └── security.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── social_account.py
│   │   ├── room.py
│   │   └── message.py
│   │
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── sso.py
│   │   ├── user.py
│   │   ├── room.py
│   │   └── message.py
│   │
│   ├── repositories/
│   │   ├── user_repository.py
│   │   ├── social_repository.py
│   │   ├── room_repository.py
│   │   └── message_repository.py
│   │
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── sso_service.py
│   │   ├── user_service.py
│   │   ├── room_service.py
│   │   ├── message_service.py
│   │   └── websocket_service.py
│   │
│   ├── websocket/
│   │   ├── connection_manager.py
│   │   └── websocket_handler.py
│   │
│   ├── dependencies/
│   │   ├── auth.py
│   │   └── current_user.py
│   │
│   ├── middleware/
│   │   └── logging.py
│   │
│   ├── exceptions/
│   │   └── handlers.py
│   │
│   ├── utils/
│   │   ├── jwt.py
│   │   ├── oauth.py
│   │   └── password.py
│   │
│   └── main.py
│
├── alembic/
├── tests/
├── Dockerfile
├── docker-compose.yml
└── requirements.txt



Authentication
├── Register
├── Login
├── Refresh Token
├── Forgot Password
├── Reset Password
├── Google SSO
├── GitHub SSO
└── Microsoft SSO

Users
├── Profile
├── Update Profile
├── Upload Avatar
└── Search Users

Roles
├── Create Role
├── Assign Role
└── Permissions

Chat
├── Create Room
├── Join Room
├── Leave Room
├── Send Message
├── Reply Message
├── Edit Message
├── Delete Message
├── Upload File
└── Message History

WebSocket
├── Online Users
├── Typing Indicator
├── Read Receipts
└── Live Notifications

Admin
├── User Management
├── Room Management
├── Login History
└── Audit Logs