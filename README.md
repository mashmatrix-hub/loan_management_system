# Enterprise Loan Management System (LMS)

A comprehensive, enterprise-level Loan Management System built with modern technologies for financial institutions to manage business loans, co-lending operations, and regulatory compliance.

## 🏗️ Architecture

```
├── backend/                 # FastAPI Application
│   ├── app/
│   │   ├── api/            # API Routes
│   │   ├── core/           # Configuration & Security
│   │   ├── models/         # Database Models
│   │   ├── schemas/        # Pydantic Schemas
│   │   ├── services/       # Business Logic
│   │   ├── utils/          # Utilities
│   │   └── main.py         # Application Entry Point
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # React Application
│   ├── src/
│   │   ├── components/     # Reusable Components
│   │   ├── pages/          # Page Components
│   │   ├── context/        # React Context
│   │   ├── services/       # API Services
│   │   └── utils/          # Utilities
│   ├── package.json
│   └── Dockerfile
├── database/               # Database Scripts
│   ├── init.sql           # Initial Schema
│   └── seed.sql           # Sample Data
├── docker-compose.yml     # Container Orchestration
└── README.md
```

## 🚀 Features

### Core Functionality
- ✅ **Multi-role Authentication**: Client/Business & Admin/Management portals
- ✅ **Loan Product Management**: Flexible loan products with customizable terms
- ✅ **Complete Loan Lifecycle**: Application → Approval → Disbursement → Repayment
- ✅ **Document Management**: Collateral documents, financial statements, contracts
- ✅ **Financial Accounting**: Automated entries, real-time reporting
- ✅ **Billing & Taxation**: Automated billing, tax compliance, invoice generation
- ✅ **Risk & Compliance**: Credit scoring, regulatory reporting, audit trails
- ✅ **Dashboard Analytics**: Comprehensive reporting and data visualization
- ✅ **Notification System**: Email and in-app notifications
- ✅ **Co-lending Support**: Multi-partner loan management and transfers

### Technical Features
- ✅ **Responsive Design**: Mobile and desktop optimized
- ✅ **RESTful APIs**: Complete API documentation with FastAPI
- ✅ **Security**: JWT authentication, input validation, SQL injection protection
- ✅ **Database**: PostgreSQL with ACID compliance
- ✅ **Containerized**: Docker deployment with persistent volumes
- ✅ **Environment Configuration**: Secure configuration management

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15
- **Authentication**: JWT with role-based access control
- **Validation**: Pydantic models
- **Documentation**: Automatic API docs with Swagger/OpenAPI

### Frontend
- **Framework**: React 18 with TypeScript
- **UI Library**: Material-UI (MUI) for enterprise components
- **State Management**: React Context + useReducer
- **HTTP Client**: Axios with interceptors
- **Charts**: Chart.js for analytics
- **Forms**: React Hook Form with validation

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Caching**: Redis (optional)
- **Monitoring**: Health checks and logging

## 📋 Prerequisites

- Docker and Docker Compose
- Git
- 8GB+ RAM recommended
- 10GB+ disk space

## 🚀 Quick Start

### 1. Clone and Navigate
```bash
git clone <repository-url>
cd loan_management_system
```

### 2. Environment Setup
```bash
# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Update database credentials in backend/.env
```

### 3. Launch with Docker
```bash
# Build and start all services
docker-compose up -d --build

# View logs
docker-compose logs -f
```

### 4. Access the Application
- **Landing Page**: http://localhost:3000
- **Client Portal**: http://localhost:3000/login
- **Admin Portal**: http://localhost:3000/admin/login
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432 (postgres:postgres)

## 👥 Default Test Accounts

### Admin Account
- **Email**: admin@lms.com
- **Password**: Admin123!
- **Role**: System Administrator

### Business Client
- **Email**: business@acmecorp.com
- **Password**: Business123!
- **Role**: Business Owner

### Individual Client
- **Email**: client@johndoe.com
- **Password**: Client123!
- **Role**: Individual Borrower

## 🏗️ Development Setup

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend Development
```bash
cd frontend
npm install
npm start
```

### Database Setup
```bash
# Start PostgreSQL
docker-compose up -d postgres

# Run migrations
docker-compose exec backend python -m alembic upgrade head

# Seed sample data
docker-compose exec postgres psql -U postgres -d loan_management -f /docker-entrypoint-initdb.d/seed.sql
```

## 📊 Sample Data

The system comes with comprehensive seed data including:
- **5 Loan Products** with varying terms and rates
- **3 User Roles** (Admin, Business, Individual)
- **10+ Sample Businesses** and individual clients
- **Sample Loan Applications** in various stages
- **Financial Transactions** and repayments
- **Document Templates** and samples

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/loan_management
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

#### Frontend (.env)
```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_ENVIRONMENT=development
```

## 🔐 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Role-Based Access Control**: Granular permission system
- **Input Validation**: Pydantic validation on all inputs
- **SQL Injection Protection**: ORM-based database queries
- **XSS Protection**: Input sanitization and CSP headers
- **HTTPS Enforcement**: SSL/TLS encryption in production
- **Rate Limiting**: API rate limiting and throttling
- **Audit Logging**: Complete audit trail for all actions

## 📈 Performance Features

- **Database Indexing**: Optimized queries with proper indexes
- **Connection Pooling**: Efficient database connection management
- **Lazy Loading**: Optimized data loading in frontend
- **Caching Strategy**: Redis-based caching for frequently accessed data
- **Compression**: Gzip compression for API responses
- **CDN Ready**: Static asset optimization for production

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
pytest --cov=app tests/
```

### Frontend Tests
```bash
cd frontend
npm test
npm run test:coverage
```

## 📦 Deployment

### Production Deployment
```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy with production settings
docker-compose -f docker-compose.prod.yml up -d
```

### Environment-Specific Configurations
- **Development**: Hot reload, debug logging, sample data
- **Staging**: Production-like environment with test data
- **Production**: Optimized builds, security hardening, monitoring

## 📚 API Documentation

FastAPI automatically generates comprehensive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the [Wiki](wiki) for detailed documentation
- Review the [API Documentation](http://localhost:8000/docs)

## 🎯 Roadmap

- [ ] **Phase 1**: Core MVP (✅ Complete)
- [ ] **Phase 2**: Advanced Analytics & Reporting
- [ ] **Phase 3**: Mobile Applications (iOS/Android)
- [ ] **Phase 4**: AI-Powered Risk Assessment
- [ ] **Phase 5**: Blockchain Integration for Smart Contracts
- [ ] **Phase 6**: Multi-tenant Architecture

---

**Built with ❤️ by MiniMax Agent**

*Enterprise-grade Loan Management System for Modern Financial Institutions*