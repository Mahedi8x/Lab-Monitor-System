# 🖥️ Centralized Computer Lab Monitoring & Telemetry System

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Architecture](https://img.shields.io/badge/Architecture-Client--Server-orange.svg)]()
[![Database](https://img.shields.io/badge/Database-MySQL-4479A1.svg?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An enterprise-ready, distributed client-server platform designed for academic institutions and enterprise computer labs to monitor, track, and manage multi-workstation lab fleets in real time.

---

## 📌 Architecture Overview

The system operates on an event-driven TCP socket client-server topology backed by a centralized relational database:

```
┌────────────────────────────────┐         TCP Sockets / Webhooks        ┌────────────────────────────────┐
│         Client Nodes           │ ────────────────────────────────────► │         Server Hub             │
│  (Workstation Agent App)       │                                       │  - Admin Auth & Sessions       │
│  - System Resource Telemetry   │ ◄──────────────────────────────────── │  - Live Workstation Status     │
│  - Active Process Monitoring   │                                       │  - Centralized GUI Dashboard   │
└────────────────────────────────┘                                       └───────────────┬────────────────┘
                                                                                         │
                                                                                         ▼
                                                                         ┌────────────────────────────────┐
                                                                         │       MySQL Database           │
                                                                         │  - Student / User Sessions     │
                                                                         │  - Host Activity Logs          │
                                                                         │  - Lab Fleet Inventory         │
                                                                         └────────────────────────────────┘
```

---

## ✨ Key Capabilities

- **Real-Time Client Telemetry:** Transmits workstation heartbeat, CPU/RAM utilization, and network connection status.
- **Centralized Admin Dashboard:** Live graphical control panel allowing lab administrators to oversee all connected workstations concurrently.
- **Secure Authentication & Session Tracking:** Role-based access control (RBAC) ensuring only authorized administrators can view telemetry or manipulate client states.
- **Relational Data Persistence:** Structured MySQL schema logging historical lab sessions, machine uptime, and active user logins.
- **Fault-Tolerant Networking:** Automatic reconnection handlers and graceful socket disconnection recovery.

---

## 🛠️ Tech Stack

- **Core Language:** Python 3.10+
- **Networking:** Python `socket`, `threading`, multi-client TCP connection pool
- **GUI Engine:** PyQt6 Modern Academic Desktop UI
- **Database Engine:** MySQL with `mysql-connector-python`
- **Security:** Hashed administrative credentials & session tokens

---

## 🚀 Quickstart & Installation

### 1. Prerequisites
- Python 3.10 or higher
- Running MySQL server instance

### 2. Clone Repository & Install Dependencies
```bash
git clone https://github.com/Mahedi8x/Lab-Monitor-System.git
cd Lab-Monitor-System
pip install -r requirements.txt
```

### 3. Database Initialization (Server PC)
1. Open `config.py` and configure your database credentials:
   ```python
   DB_CONFIG = {
       "host": "localhost",
       "user": "root",
       "password": "YOUR_MYSQL_PASSWORD",
       "database": "lab_monitor"
   }
   ```
2. Initialize database tables and relational schemas:
   ```bash
   python database/setup_db.py
   ```

### 4. Running the System

#### A. Launch the Server (Admin Login & Console):
```bash
python server/login_app.py
```

#### B. Launch Client Agents (On Lab PCs):
1. In `config.py` on client machines, specify the server's local network IP:
   ```python
   SERVER_IP = "192.168.1.100"  # Replace with actual server IP
   SERVER_PORT = 5000
   ```
2. Start the workstation background monitor:
   ```bash
   python client/client_app.py
   ```

---

## 📁 Repository Structure

```text
Lab-Monitor-System/
├── client/                  # Client Workstation Agent
│   ├── client_app.py        # GUI interface for client nodes
│   └── client_backend.py    # Socket networking & system telemetrics
├── server/                  # Centralized Administration Hub
│   ├── server_app.py        # Real-time administrator master dashboard
│   ├── server_backend.py    # Multi-threaded TCP socket listener & dispatcher
│   ├── auth.py              # User authentication & token management
│   └── login_app.py         # Admin authentication portal
├── database/                # Relational Data Layer
│   ├── schema.py            # DDL schemas & table definitions
│   ├── setup_db.py          # Auto-provisioning database script
│   └── view_db.py           # CLI database inspection tool
├── config.py                # Global network & database configuration
├── requirements.txt         # Project dependencies
└── README.md                # Comprehensive documentation
```

---

## 👨‍💻 Author

**MD Mohiuddin Mahedi**  
- GitHub: [@mehedi2351](https://github.com/mehedi2351) / [@Mahedi8x](https://github.com/Mahedi8x)  
- Email: mohiuddinmahadi08@gmail.com  
- Portfolio: [Interactive Developer Profile](https://github.com/mehedi2351)
