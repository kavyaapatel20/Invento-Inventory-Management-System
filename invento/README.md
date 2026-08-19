# 📦 Invento

### Modern Inventory Management & Stock Control System

Invento is a production-ready, feature-rich **Full Stack Inventory Management System** built with Python, Django 4.2, SQLite 3, Bootstrap 5, Chart.js, and xhtml2pdf. It features a modern, clean light-themed user interface, role-based access control, automatic concurrency-safe stock updates, interactive analytical charts, and immediate report exports in CSV and PDF formats (localized to Indian Rupees ₹).

---

## 🔑 Role-Based Access Control (RBAC)

The system enforces strict permission boundaries across three distinct user roles:

| Module / Feature | Administrator (`Admin`) | Manager (`Manager`) | Staff (`Staff`) |
| :--- | :---: | :---: | :---: |
| **Landing & Dashboard** | Access All | Access All | Access All (KPI-restricted) |
| **Products List & CRUD** | Full Access | Full Access | View Inventory Status Only |
| **Categories List & CRUD** | Full Access | No Access | No Access |
| **Suppliers List & CRUD** | Full Access | No Access | No Access |
| **Record Purchase (Incoming)**| Full Access | Full Access | Full Access |
| **Record Sale (Outgoing)** | Full Access | Full Access | Full Access |
| **CSV & PDF Reports** | Full Access | Full Access | No Access |

---

## ✨ Features Breakdown

### 1. Minimalist Light-Themed Landing Page (`/`)
* **Clean Aesthetics**: Sleek light-gradient background with floating animations, a crisp card, and clear call-to-actions.
* **Direct Actions**: A single focused "Get Started" button to navigate immediately to the login workspace.

### 2. Analytics Dashboard (`/dashboard/`)
* **Dynamic Role Filtering**: Automatically hides metrics columns that the logged-in user doesn't have permissions to view:
  * **Admin**: Shows 6 metric cards (Products, Categories, Suppliers, Purchases, Sales, Low Stock).
  * **Manager**: Shows 4 metric cards (Products, Purchases, Sales, Low Stock).
  * **Staff**: Shows 3 metric cards (Purchases, Sales, Low Stock).
* **Interactive KPIs**: Clickable cards that link immediately to the corresponding details lists or filters.
* **Monthly Trends (Chart.js)**: Line graph comparing **Sales Revenue** vs **Purchase Expenses** (formatted in Indian Rupees ₹) over the last 6 months with smooth linear gradients under the curves.
* **Category Distribution**: Doughnut chart illustrating stock distribution across all categories.
* **Recent Activity Feed**: Instantly displays the last 5 purchases and sales recorded.

### 3. Concurrency-Safe Stock Logic
* **Database Row Locking**: Employs `select_for_update()` inside `transaction.atomic()` during transaction inputs to lock product registers, blocking database race conditions during concurrent sales/purchases.
* **Automatic Adjustment**: Purchases increment product quantities; sales decrement product quantities. Built-in validation blocks sales exceeding available quantities.

### 4. Report Center & Localization (`/reports/`)
* **Indian Rupees (₹)**: Localized currency configuration across all pages, forms, logs, trends charts, CSV data, and PDF reports.
* **CSV Export**: Clean outputs formatted with correct symbols.
* **Stunning PDF Exports**: Generates clean, printable invoices/summaries using `xhtml2pdf` with custom page templates, footer frame integration, and dynamic page counters (`Page X of Y`).

---

## 🔐 Seeded Test Accounts

Use the following preconfigured credentials to sign in and test different system permission scopes:

* **Administrator** (Full permissions):
  * **Username**: `admin`
  * **Password**: `adminpassword123`
* **Manager** (Products, Transactions, and Reports):
  * **Username**: `manager`
  * **Password**: `managerpassword123`
* **Staff Member** (Transactions input only):
  * **Username**: `staff`
  * **Password**: `staffpassword123`

---

## 🛠️ Tech Stack

* **Backend**: Python 3.9+ / Django 4.2 LTS
* **Database**: SQLite 3 (with relational row locking)
* **Frontend CSS**: Bootstrap 5.3 / FontAwesome 6.4 / Google Fonts (Outfit, Inter)
* **Frontend JS**: jQuery 3.6 / DataTables 1.13 / Chart.js 4.4
* **PDF Compiler**: xhtml2pdf / ReportLab

---

## 🚀 Getting Started

Follow these step-by-step instructions to set up and run the project locally:

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd "Inventory management system/invento"
```

### 2. Activate the Virtual Environment
Shorthand activation for macOS terminal sessions:
```bash
source venv/bin/activate
```
For Windows Command Prompt:
```cmd
venv\Scripts\activate
```

### 3. Install Dependencies
Verify or download the required package requirements:
```bash
pip install -r requirements.txt
```

### 4. Apply Database Migrations
Create the SQLite tables and apply schema updates:
```bash
python manage.py migrate
```

### 5. Seed Mock Data (Highly Recommended)
Wipe the current database and populate clean test accounts, products, and 6 months of transaction history:
```bash
python manage.py seed_data
```

### 6. Run the Server
Launch the local development server:
```bash
python manage.py runserver
```
Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your web browser.

---

## 📁 Directory Structure

```text
invento/
├── accounts/          # Custom User model, auth logins, role decorators, seeder command
├── categories/        # Product Classification modules (Admin CRUD only)
├── suppliers/         # Warehouse Supplier index modules (Admin CRUD only)
├── products/          # Base inventory item CRUD (Admin/Manager only) and tracking logs
├── purchases/         # Incoming stock addition tracking and transactional logic
├── sales/             # Outgoing stock deduction tracking and row-locking validations
├── reports/           # CSV exports and PDF ReportLab compiling views
├── static/            # Styling sheets (style.css with premium theme styles)
├── templates/         # HTML structure templates (dashboard, landing pages, forms)
├── db.sqlite3         # SQLite Database file
├── requirements.txt   # Required package dependencies
├── manage.py          # Django entrypoint script
└── README.md          # Project instructions
```
