<div align="center">

# Order Management System

A serverless microservices-based order management application with event-driven architecture

</div>

<br>
<br>

## Overview

This project is a modern full-stack order management system built with **microservices architecture** and **event-driven patterns**. It demonstrates the implementation of a complete order lifecycle with automatic state transitions, from creation through delivery or cancellation.

The application is composed of independent services:
- **Orders API**: RESTful microservice for order management with state machine workflow
- **Notification Service**: Event-driven Lambda function triggered by DynamoDB Streams for real-time alerts

While the system is designed with scalability in mind, the current implementation focuses on demonstrating core microservices principles with the flexibility to evolve into a more complex event-driven architecture as business requirements grow.

The application follows cloud-native best practices, leveraging AWS managed services to ensure scalability, reliability, and minimal operational overhead. All infrastructure is defined as code using AWS SAM (Serverless Application Model) and CloudFormation templates, enabling automated deployments and consistent environments across development and production.

<br>
<br>

## Key Features

### Infrastructure as Code
All infrastructure is defined as code using AWS SAM and CloudFormation templates:
- **Reproducibility**: Environments can be recreated consistently
- **Version Control**: Infrastructure changes tracked in Git
- **Automation**: CI/CD pipelines and automated deployments
- **Self-Documentation**: Infrastructure is self-documenting through code

### Microservices Benefits
- **Independent Deployment**: Each service can be deployed separately
- **Technology Flexibility**: Services can use different technologies
- **Scalability**: Scale services independently based on demand
- **Resilience**: Failure in one service doesn't affect others

### Event-Driven Patterns
- **Real-time Processing**: DynamoDB Streams enable instant reactions to data changes
- **Decoupling**: Services communicate through events, not direct calls
- **Extensibility**: Easy to add new event consumers without modifying existing code

<br>
<br>

## Screenshots

### Order List View
![Order List View](docs/images/main.png)

<div align="center">
  <table>
    <tr>
      <td width="50%">
        <h4 align="center">Kanban Board</h4>
        <img src="docs/images/kabban.png" alt="Kanban Board" width="100%">
      </td>
      <td width="50%">
        <h4 align="center">Order Details - Actions</h4>
        <img src="docs/images/details-actions.png" alt="Order Details with Actions" width="100%">
      </td>
    </tr>
    <tr>
      <td width="50%">
        <h4 align="center">Order Details - Finished</h4>
        <img src="docs/images/details-finished.png" alt="Order Details Finished" width="100%">
      </td>
      <td width="50%">
        <h4 align="center">Dark Mode</h4>
        <img src="docs/images/dark.png" alt="Dark Mode Interface" width="100%">
      </td>
    </tr>
  </table>
</div>

<br>
<br>

## Architecture

### Architecture Diagrams

<div align="center">

#### System Architecture
![System Architecture](docs/diagrams/architecture.png)

#### Deployment Architecture
![AWS Infrastructure and Deployment](docs/diagrams/deploy.png)

</div>

<br>

### Microservices Architecture

The system is built using a **microservices architecture**, where each service is independently deployable and focuses on a specific business capability.

#### Orders API Service

The orders API follows a layered architecture based on Clean Architecture principles, ensuring separation of concerns and maintainability:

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

#### Notification Service

An **event-driven microservice** that reacts to order state changes in real-time:

- **Trigger**: DynamoDB Streams (captures data modification events)
- **Processing**: AWS Lambda function processes stream records
- **Notification**: AWS SNS (Simple Notification Service) for alert delivery
- **Use Case**: Sends support alerts when high-value orders (>$1000) are cancelled

**Current Implementation:**
The notification service is implemented as a lightweight Lambda function that monitors DynamoDB Streams for order status changes. When a high-value order is cancelled, it automatically triggers an SNS notification to the support team.

**Future Scalability:**
While currently focused on a specific use case, this service is designed to be the foundation for a more sophisticated event-driven notification system. Future enhancements could include:
- Multiple notification channels (Email, SMS, Slack, webhooks)
- Complex event processing and business rules
- Integration with third-party services (CRM, analytics, monitoring)
- Custom notification templates and user preferences
- Event replay and audit capabilities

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
- `Pending` → `Processing` → `Shipped` → `Delivered`
- Can be cancelled at any stage (transitions to `Cancelled`)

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

<br>
<br>

## Deployment

### Prerequisites

Before deploying, ensure you have the following installed and configured:

#### AWS SAM CLI Installation

AWS SAM (Serverless Application Model) CLI is required for backend deployment.

**Linux/Dev Container:**
```bash
curl -L https://github.com/aws/aws-sam-cli/releases/latest/download/aws-sam-cli-linux-x86_64.zip -o sam-cli.zip
unzip -q sam-cli.zip -d sam-installation
sudo ./sam-installation/install
rm -rf sam-cli.zip sam-installation
```

Verify installation:
```bash
sam --version
```

#### AWS Credentials Configuration

Configure your AWS credentials using the AWS CLI:

```bash
aws configure
```

You will be prompted to enter:
- **AWS Access Key ID**: Your AWS access key
- **AWS Secret Access Key**: Your AWS secret key
- **Default region name**: Your preferred AWS region
- **Default output format**: Preferred format

### Backend Deployment

The backend uses AWS SAM for infrastructure provisioning and deployment.

```bash
cd backend
./deploy.sh
```

This automated script will:
- Check and create S3 bucket for deployment artifacts if it doesn't exist
- Install Python dependencies using Poetry
- Generate `requirements.txt` from Poetry lockfile
- Build the Lambda function package
- Create/update DynamoDB table
- Deploy API Gateway with proper routes
- Configure IAM roles and permissions
- Set up environment variables and configurations
- Display the API endpoint URL

### Frontend Deployment

The frontend is deployed to AWS S3 as a static website.

```bash
cd frontend
./deploy.sh
```

This automated script will:
- Build the optimized production bundle
- Upload static assets to S3
- Invalidate CloudFront cache for immediate updates
- Configure bucket policies and CDN settings

### Notification Service Deployment

The notification service is deployed manually as an AWS Lambda function:

1. Create the Lambda function in AWS Console
2. Upload the `notifications/notify.py` script
3. Configure environment variables:
   - `SNS_TOPIC_ARN`: ARN of the SNS topic for notifications
4. Set up DynamoDB Stream trigger on the orders table
5. Grant necessary IAM permissions:
   - DynamoDB Streams read permissions
   - SNS publish permissions
   - CloudWatch Logs write permissions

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

Test coverage includes:
- State machine transitions and workflows
- Order service business logic
- API endpoint validation
- Data filtering and query operations