# Courtie

Courtie is a web application for finding public sports venues, checking live activity, joining games, and coordinating with other players.

The project was created as a final project for the Field Project course. The main idea is to help users find sports places in Almaty and understand whether there are people playing or planning games there.

## Main features

- User registration and login
- JWT-based authentication
- User profile and public profiles
- Interactive map with sports venues
- Sport type filtering
- Venue details page
- Join / leave venue activity
- Player list with skill level and age group
- Venue message board
- Delete own messages
- Report inappropriate messages
- Admin moderation panel
- Admin venue management
- Scheduled games/events
- Create, join, edit, cancel and delete own games
- Admin can manage events
- One active created event per user
- Game lifecycle filtering

## Tech stack

### Frontend
- Vue 3
- Vite
- JavaScript
- CSS / Tailwind-style styling
- Leaflet
- OpenStreetMap

### Backend
- FastAPI
- SQLAlchemy
- SQLite
- JWT authentication
- Passlib password hashing

## Project structure

```text
Courtie/
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── seed.py
│   ├── create_admin.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── postcss.config.js
│
├── .gitignore
└── README.md
