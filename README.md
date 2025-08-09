# Scalable Web Scraping API

A containerized web scraping solution built with Python, FastAPI, and PostgreSQL, designed for scalability and ease of deployment.

## Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   FastAPI       │    │  Scraper Worker  │    │   PostgreSQL    │
│   REST API      │◄──►│  (Python +       │◄──►│   Database      │
│   Server        │    │   Playwright)    │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Components

### 🚀 FastAPI Server
- **Purpose**: Simple REST API server that handles client requests
- **Features**:
  - Trigger scraping jobs
  - Return cached/stored results
  - Health checks and monitoring endpoints
- **Technology**: FastAPI (Python)

### 🔄 Scraper Worker
- **Purpose**: Handles the actual web scraping operations
- **Features**:
  - Runs on schedule or queue-based triggers
  - Browser automation using Playwright
  - Containerized for isolation and scalability
- **Technology**: Python + Playwright
- **Deployment**: Separate container from API server

### 📊 PostgreSQL Database
- **Purpose**: Data storage layer
- **Features**:
  - Temporary caching of scraping results
  - Persistent storage for long-term data
  - Job queue management
- **Technology**: PostgreSQL

## Development Setup

### Prerequisites
- Docker
- Docker Compose
- Python 3.9+

### Local Development
```bash
# Clone the repository
git clone <repository-url>
cd testProject

# Start all services with Docker Compose
docker-compose up -d

# Access the API
curl http://localhost:8000/health
```

## API Endpoints

### Core Endpoints
- `GET /health` - Health check
- `POST /scrape` - Trigger a new scraping job
- `GET /results/{job_id}` - Get scraping results
- `GET /jobs` - List all jobs and their status

## Deployment Options

### 🌐 Linode VPS Deployment
The application is designed to be deployed on a Linode VPS with the following setup:
- Docker containers for easy deployment
- Environment-based configuration
- Automated deployment scripts
- SSL certificate management

### Deployment Steps
1. Provision Linode VPS
2. Install Docker and Docker Compose
3. Clone repository and configure environment variables
4. Deploy using Docker Compose
5. Configure reverse proxy (nginx) and SSL

## Project Structure
```
testProject/
├── api/                    # FastAPI application
│   ├── app/
│   ├── requirements.txt
│   └── Dockerfile
├── scraper/               # Scraper worker
│   ├── src/
│   ├── requirements.txt
│   └── Dockerfile
├── database/              # Database migrations and setup
├── docker-compose.yml     # Local development setup
├── docker-compose.prod.yml # Production deployment
├── deploy/                # Deployment scripts
└── README.md
```

## Configuration

### Environment Variables
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection for job queue (optional)
- `SCRAPER_SCHEDULE` - Cron expression for scheduled scraping
- `API_PORT` - Port for FastAPI server (default: 8000)

## Features

### 🔧 Scalability
- Containerized architecture allows horizontal scaling
- Separate worker containers can be scaled independently
- Database connection pooling for high concurrency

### 🛡️ Reliability
- Health checks for all components
- Retry mechanisms for failed scraping jobs
- Data persistence and backup strategies

### 📈 Monitoring
- Built-in logging and metrics
- Job status tracking
- Performance monitoring endpoints

## Getting Started

1. **Setup Development Environment**
   ```bash
   docker-compose up -d
   ```

2. **Test the API**
   ```bash
   curl http://localhost:8000/health
   ```

3. **Trigger a Scraping Job**
   ```bash
   curl -X POST http://localhost:8000/scrape \
     -H "Content-Type: application/json" \
     -d '{"url": "https://example.com", "selector": ".content"}'
   ```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.
