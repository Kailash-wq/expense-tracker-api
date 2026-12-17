# Expense Tracker API

A RESTful Expense Tracker API built using **Python, FastAPI, PostgreSQL, and SQLAlchemy**.

This project allows users to register, log in, and manage their personal expenses securely using JWT authentication.

## Features

- User registration and login
- Password hashing
- JWT-based authentication and authorization
- Create, read, update, and delete expenses
- User-specific expense management
- Filter expenses by category
- Sort expenses by amount, date, or title
- Pagination using skip and limit
- Filter expenses by date range
- Overall expense summary
- Category-wise expense summary
- PostgreSQL database integration

## Technologies Used

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- JWT
- Argon2 password hashing
- Git and GitHub

## Project Structure

```text
expense_tracker/
├── main.py
├── models.py
├── database.py
├── database_models.py
├── security.py
├── requirements.txt
├── .gitignore
└── .env
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/Kailash-wq/expense-tracker-api
```

2. Navigate into the project directory:

```bash
cd expense-tracker-api
```

3. Create and activate a virtual environment:

```bash
python -m venv myenv
```

Windows:

```bash
myenv\Scripts\activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Create a `.env` file in the project root and configure:

```env
DATABASE_URL=your_database_connection_string
SECRET_KEY=your_secret_key
```

Use your own PostgreSQL database connection string and a securely generated secret key. Never commit `.env` to GitHub.

6. Start the FastAPI server:

```bash
uvicorn main:app --reload
```

## API Documentation

Once the server is running, access the interactive Swagger documentation at:

```text
http://127.0.0.1:8000/docs
```

## Authentication

Protected endpoints require a valid JWT access token.

Authenticate through the login endpoint and use the Swagger Authorize option to access protected endpoints.

## Author

Developed as a backend development project using Python and FastAPI.