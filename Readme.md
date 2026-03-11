
# Flask Banking API

A secure RESTful banking API built with Flask, Flask-RESTful, and MongoDB. Supports user registration, account management, transfers, loans, and balance inquiries with bcrypt password hashing and transaction fees.

## Features

- User registration with hashed passwords
- Add funds to account (0.1 transaction fee)
- Transfer money between users (0.1 fee per transfer)
- View account balance and debt
- Take loans (increases cash and debt)
- Repay loans
- BANK account automatically manages transaction fees

## Tech Stack

- Backend: Flask, Flask-RESTful
- Database: MongoDB
- Security: bcrypt password hashing
- Deployment: Docker-ready

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/register` | POST | Register new user |
| `/add` | POST | Add money to account |
| `/transfer` | POST | Transfer money to another user |
| `/balance` | POST | Get account balance |
| `/takeloan` | POST | Take a loan |
| `/payloan` | POST | Repay loan |

## Quick Start

### Prerequisites
- Docker (for MongoDB)
- Python 3.8+
- `pip install flask flask-restful pymongo bcrypt`

### 1. Run MongoDB
```bash
docker run -d --name mongodb -p 27017:27017 mongo
```

### 2. Run the API
```bash
python app.py
```

API will be available at `http://localhost:5000`

## API Usage Examples

### Register
```bash
curl -X POST http://localhost:5000/register \
-H "Content-Type: application/json" \
-d '{"Username": "john", "Password": "password123"}'
```

### Add Money
```bash
curl -X POST http://localhost:5000/add \
-H "Content-Type: application/json" \
-d '{"username": "john", "password": "password123", "amount": 100}'
```

### Get Balance
```bash
curl -X POST http://localhost:5000/balance \
-H "Content-Type: application/json" \
-d '{"Username": "john", "Password": "password123"}'
```

### Transfer Money
```bash
curl -X POST http://localhost:5000/transfer \
-H "Content-Type: application/json" \
-d '{"Username": "john", "Password": "password123", "To": "jane", "Amount": 50}'
```

## Request Format

All endpoints expect JSON:
```json
{
  "Username": "username",
  "Password": "password",
  "amount": 100  // or LoanAmount, LoanMoney, etc.
}
```

## Response Format

```json
{
  "Status_code": 200,
  "Message": "Success message"
}
```

## Error Codes

- `301`: Username exists / invalid username
- `302`: Incorrect password
- `303`: Insufficient funds
- `304`: Invalid amount
- `305`: Receiver doesn't exist

## Database Schema

```javascript
{
  "Username": "String",
  "Password": "bcrypt hash",
  "Own": Number,    // Account balance
  "Debt": Number    // Outstanding loans
}
```

## Security Features

- Passwords hashed with bcrypt
- Transaction fees prevent abuse
- Input validation on all endpoints
- Credential verification required for all money operations

## Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "app.py"]
```

