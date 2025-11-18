# Multi-Account Management System (MAMS)

A comprehensive system for managing multiple brand/client accounts from a single dashboard. Built with React TypeScript, FastAPI, and PostgreSQL with multi-tenancy support.

## Features

- **Unified Inbox**: View and manage messages from all accounts in one place
- **Role-Based Access Control**: Team management with granular permissions
- **Cross-Account Analytics**: Compare performance across multiple accounts
- **Centralized Asset Library**: Shared media and document storage
- **Approval Workflows**: Customizable approval processes per account
- **White-Label Reporting**: Generate branded reports for agencies

## Tech Stack

- **Frontend**: React 18, TypeScript, Tailwind CSS, TanStack Query, Zustand
- **Backend**: FastAPI, SQLAlchemy, Pydantic
- **Database**: PostgreSQL with multi-tenancy
- **Authentication**: OAuth2 with JWT tokens
- **Task Queue**: Celery with Redis

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Node.js 20+ (for local development)
- Python 3.11+ (for local development)

### Quick Start with Docker

```bash
# Clone the repository
git clone <repository-url>
cd Multi-Account-Management-System

# Start all services
docker-compose up -d

# The application will be available at:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

### Local Development

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints/     # API route handlers
│   │   ├── core/              # Config, security, database
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   └── services/          # Business logic
│   ├── alembic/               # Database migrations
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   ├── store/             # Zustand stores
│   │   ├── types/             # TypeScript types
│   │   └── utils/             # Utility functions
│   └── package.json
├── docker-compose.yml
└── README.md
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Environment Variables

### Backend

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | PostgreSQL connection string | postgresql://postgres:postgres@localhost:5432/mams_db |
| SECRET_KEY | JWT secret key | (required) |
| REDIS_URL | Redis connection string | redis://localhost:6379 |
| GOOGLE_CLIENT_ID | Google OAuth client ID | |
| GOOGLE_CLIENT_SECRET | Google OAuth client secret | |

See `backend/.env.example` for all available variables.

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests and linting
4. Submit a pull request

## License

MIT License
