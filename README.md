# 🚚 Dispatch — Delivery Management Console

A full-stack delivery management application designed to manage orders,
automatically assign riders, track deliveries in real time, and monitor
delivery operations through an interactive dashboard.

## 🌐 Live Deployment

- Live Website: https://delivery-management-console-inky.vercel.app
- Backend API: https://delivery-management-console-27dk.onrender.com
- API Documentation: https://delivery-management-console-27dk.onrender.com/docs
- GitHub: https://github.com/AnshDogra/delivery-management-console

## ✨ Key Features

- JWT-based authentication
- Role-based access for Admin and Riders
- Order creation and management
- Automatic order cancellation after 2 minutes if not accepted
- Automatic rider assignment
- Rider capacity validation
- Server-side rider movement simulation
- Automatic order pickup and delivery
- Live rider tracking using OpenStreetMap
- Interactive analytics dashboard
- Order search and status filtering
- Dark and light themes
- Responsive user interface

## 🛠️ Technology Stack

### Frontend
- React.js
- Vite
- Framer Motion
- Lucide React
- Recharts
- React Leaflet
- OpenStreetMap

### Backend
- Python
- FastAPI
- SQLAlchemy
- JWT Authentication
- Asyncio Background Worker

### Database
- PostgreSQL

### Deployment
- Frontend: Vercel
- Backend: Render
- Database: Render PostgreSQL
- Version Control: Git and GitHub

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Admin / Rider] --> B[React Frontend]
    B --> C[FastAPI REST API]
    C --> D[PostgreSQL Database]
    E[Background Worker] --> D
    E --> F[Automatic Rider Assignment]
    E --> G[Order Cancellation]
    E --> H[Rider Movement Simulation]
    E --> I[Automatic Pickup and Delivery]
```

## 📦 Order Lifecycle

```mermaid
flowchart TD
    A[Placed] --> B[Accepted]
    A -->|Not accepted within 2 minutes| C[Cancelled]
    B --> D[Rider Assigned]
    D --> E[Picked Up]
    E --> F[Delivered]
```

## ⚙️ Core Business Logic

### Automatic Rider Assignment

Once an order is accepted, the backend identifies an eligible
rider based on availability and capacity. Orders are assigned
automatically without manual rider selection.

### Automatic Cancellation

Orders that remain unaccepted for more than 2 minutes
are automatically cancelled by the background worker.

### Rider Capacity Management

Riders cannot be assigned orders beyond their maximum capacity.
Capacity becomes available again after order completion.

### Rider Movement

The background worker simulates rider movement towards the
store and customer locations. The frontend displays rider
coordinates received from the backend.

### Automatic Pickup and Delivery

Order status changes automatically when the simulated rider
reaches the corresponding pickup or delivery location.

## 📊 Demo Dataset

The application includes a database seeding script that creates:

| Entity | Count |
|--------|------:|
| Users | 11 |
| Stores | 5 |
| Riders | 10 |
| Orders | 200 |

Order statuses and dashboard statistics are updated dynamically
as deliveries progress.

## 🔑 Demo Access

### Admin

- Email: admin@delivery.com
- Password: Admin@123

### Rider

Use the Rider demo access button available on the login page.

These credentials are intended for demonstration purposes only.

## 🚀 Local Installation

### 1. Clone the Repository

```bash
git clone https://github.com/AnshDogra/delivery-management-console.git
cd delivery-management-console
```

### 2. Backend Setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file inside the backend directory.

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/database_name
JWT_SECRET=your_random_secret_key
JWT_ALGORITHM=HS256
```

Create a local PostgreSQL database and replace the placeholder
credentials with your own values.

Initialize the demo database:

```bash
python seed.py
```

Start the backend:

```bash
uvicorn main:app --reload
```

Backend URL:

http://localhost:8000

Swagger Documentation:

http://localhost:8000/docs

### 3. Frontend Setup

Open a separate terminal from the project root:

```bash
cd frontend
npm install
```

Create a `.env` file inside the frontend directory:

```env
VITE_API_URL=http://localhost:8000
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

http://localhost:5173

## 📂 Project Structure

```text
delivery-management-console/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── auth.py
│   ├── orders.py
│   ├── movement.py
│   ├── worker.py
│   ├── seed.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   └── style.css
│   ├── package.json
│   └── index.html
│
├── .gitignore
└── README.md
```

## 🔒 Security

- JWT-based authentication
- Password hashing
- Role-based authorization
- Environment variables for sensitive credentials
- Restricted CORS configuration
- Server-side business logic

## 📌 Known Limitations

- Rider movement is simulated on the backend rather than
  collected from physical GPS devices.
- Render free-tier services may sleep during inactivity,
  temporarily pausing background processing.
- Initial requests after inactivity may take longer.

## 🔮 Future Enhancements

- Real GPS integration
- WebSocket-based live tracking
- Route optimization
- Delivery ETA prediction
- Real-time notifications
- Customer-facing order tracking

## 👨‍💻 Developer

**Ansh Dogra**

B.Tech — Electronics and Computer Science

Ramdeobaba University, Nagpur

GitHub: https://github.com/AnshDogra

---

Developed as part of a Full-Stack Development Internship Assignment.