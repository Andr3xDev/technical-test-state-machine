<div align="center">

# Order Management System

A serverless order management application with state machine workflow

</div>

<br>
<br>

## Overview

This project is a modern full-stack order management system built with serverless architecture and Infrastructure as Code principles. It demonstrates the implementation of a complete order lifecycle with automatic state transitions, from creation through delivery or cancellation.

The application follows cloud-native best practices, leveraging AWS managed services to ensure scalability, reliability, and minimal operational overhead. All infrastructure is defined as code using AWS SAM (Serverless Application Model) and CloudFormation templates, enabling automated deployments and consistent environments across development and production.

<br>
<br>

## Screenshots

### Order List View
<!-- Screenshot of the orders list page -->

### Order Details
<!-- Screenshot of order details view -->

### Order Filters
<!-- Screenshot of filtering options -->

<br>
<br>

## Architecture

### Architecture Diagram
<!-- Diagram showing the overall system architecture -->

### Deployment Diagram
<!-- Diagram showing AWS infrastructure and deployment -->

### Backend Architecture

The backend follows a layered architecture based on Clean Architecture principles, ensuring separation of concerns and maintainability:

- **Presentation Layer**: FastAPI controllers handling HTTP requests and responses
- **Application Layer**: Service layer containing business logic and orchestration
- **Domain Layer**: Core business models, schemas, and domain rules
- **Infrastructure Layer**: Repository pattern for data access and external services integration

**Technology Stack:**
- **Framework**: FastAPI (Python 3.12)
- **Database**: AWS DynamoDB
- **Deployment**: AWS Lambda + API Gateway
- **State Management**: AWS Step Functions
- **IaC**: AWS SAM (Serverless Application Model)

The layered architecture ensures that business logic remains independent of frameworks and infrastructure, making the codebase testable, maintainable, and adaptable to changes.

### Frontend Architecture

A modern React application built with TypeScript and functional components, following best practices for performance and user experience.

**Technology Stack:**
- **Framework**: React 19 + TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: TanStack Query (React Query)
- **UI Components**: Radix UI primitives
- **Deployment**: AWS S3 + CloudFront

### Order States

Orders automatically transition through the following states:
- `PENDING` → `PROCESSING` → `SHIPPED` → `DELIVERED`
- Can be cancelled at any stage (transitions to `CANCELLED`)

<br>
<br>

## Running Locally

### Prerequisites

- Docker and Docker Compose
- AWS credentials configured (for DynamoDB access)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd order-management-system
```

2. Set up environment variables (create `.env` file):
```bash
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_SESSION_TOKEN=your_session_token  # if using temporary credentials
AWS_REGION=us-east-1
TABLE_NAME=orders
```

3. Start the application:
```bash
docker-compose up
```

The application will be available at:
- **Backend API**: http://localhost:8000
- **Frontend**: http://localhost:5173
- **API Documentation (Swagger)**: http://localhost:8000/docs
- **Alternative API Docs (ReDoc)**: http://localhost:8000/redoc

### Creating Orders

Orders can only be created via external HTTP clients like Postman, curl, or the Swagger UI.

**Example using curl:**
```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "product_ids": ["laptop", "mouse", "keyboard"],
    "amount": 299.99
  }'
```

**Example using Swagger:**
1. Navigate to http://localhost:8000/docs
2. Expand the `POST /api/orders` endpoint
3. Click "Try it out"
4. Enter the request body and execute

<br>
<br>

## Infrastructure as Code

The entire infrastructure is defined as code using AWS SAM and CloudFormation templates. This approach provides several benefits:

- **Reproducibility**: Environments can be recreated consistently
- **Version Control**: Infrastructure changes are tracked in Git
- **Automation**: Enables CI/CD pipelines and automated deployments
- **Documentation**: Infrastructure is self-documenting through code
- **DevOps Best Practices**: Facilitates collaboration between development and operations

<br>
<br>

## Deployment

### Backend Deployment

The backend uses AWS SAM for infrastructure provisioning and deployment.

```bash
cd backend
./deploy.sh
```

This automated script will:
- Build the Lambda function package
- Create/update DynamoDB table
- Deploy API Gateway with proper routes
- Configure IAM roles and permissions
- Set up environment variables and configurations

### Frontend Deployment

The frontend is deployed to AWS S3 with CloudFront CDN for global distribution.

```bash
cd frontend
./deploy.sh
```

This automated script will:
- Build the optimized production bundle
- Upload static assets to S3
- Invalidate CloudFront cache for immediate updates
- Configure bucket policies and CDN settings

<br>
<br>

## API Documentation

When running locally or in production, comprehensive API documentation is available:

- **Swagger UI**: Interactive API documentation with the ability to test endpoints
- **ReDoc**: Clean, responsive API documentation

Both documentation interfaces are automatically generated from the FastAPI application and include:
- All available endpoints
- Request/response schemas
- Example payloads
- Authentication requirements (if any)

<br>
<br>

## Testing

### Backend Tests

The backend includes comprehensive unit and integration tests.

```bash
cd backend
poetry install
poetry run pytest
```