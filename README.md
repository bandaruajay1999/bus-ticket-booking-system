# Bus Ticket Booking System

A full-stack web application for managing bus ticket reservations, bus schedules, customers, payments, and tickets. This project was developed as an Advanced Database academic project using Flask and MongoDB.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-lightgrey)
![MongoDB](https://img.shields.io/badge/MongoDB-Database-green)
![Status](https://img.shields.io/badge/Status-Academic%20Project-orange)

## Features

- Admin login and dashboard
- Bus company registration and verification flow
- Location management
- Bus and schedule management
- Customer registration and login
- Seat booking flow
- Payment and ticket management
- MongoDB collections for customers, buses, schedules, bookings, payments, and tickets

## Tech Stack

- **Backend:** Python, Flask
- **Database:** MongoDB, PyMongo
- **Frontend:** HTML, CSS, JavaScript
- **Tools:** Git, GitHub

## Project Structure

```text
bus-ticket-booking-system/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── static/
│   ├── bus/
│   └── layout/
├── templates/
└── docs/
    ├── Bus Ticket Booking System Documentation.pdf
    └── Bus Ticket Booking System PPT.pptx
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/bus-ticket-booking-system.git
cd bus-ticket-booking-system
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start MongoDB

Make sure MongoDB is running locally on:

```text
mongodb://localhost:27017/
```

Or create a `.env` file using `.env.example` and update your MongoDB connection string.

### 5. Run the application

```bash
python main.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000/
```

## Default Admin Login

```text
Username: admin
Password: admin
```

> For production use, change these credentials using environment variables.

## Database Collections

The application uses the following MongoDB collections:

- `admin`
- `busOwner`
- `bus`
- `locations`
- `schedules`
- `customers`
- `bookings`
- `payments`
- `tickets`

## Screenshots

Add screenshots here after running the project locally.

```markdown
![Home Page](screenshots/home.png)
![Booking Page](screenshots/booking.png)
```

## Future Improvements

- Add password hashing
- Add form validation
- Add role-based access control improvements
- Add Docker support
- Add CI/CD pipeline using GitHub Actions
- Add unit and integration tests
- Deploy on cloud using AWS or Azure

## Author

**Ajay Bandaru**  
Cloud | Infrastructure | Platform Engineer | AWS | Kubernetes | Terraform | DevOps | SRE

## License

This project is for academic and portfolio use.
