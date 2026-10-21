# How to Open and Run LAND-XAI

This guide provides step-by-step instructions on extracting, opening, and executing the **LAND-XAI — AI-Based Multi-Temporal Land Transformation Intelligence and Early-Warning System for Karnataka**.

---

## 1. ZIP File Locations

The complete project has been packaged into portable, self-contained ZIP archives:

* **Primary Archive Location:**  
  `C:\Users\Admin\.gemini\antigravity\scratch\LAND-XAI.zip`
* **In-Project Backup Copy:**  
  `C:\Users\Admin\.gemini\antigravity\scratch\LAND-XAI\LAND-XAI-Complete.zip`

### What is Included in the ZIP:
* **All 19 Research Stages & Modules** (Full source code).
* **Python FastAPI Scientific ML Service** (`ml-service/`).
* **React 18 Leaflet GIS Dashboard Source & Pre-Built Static Bundle** (`frontend/` and `frontend/dist/`).
* **Java 21 Spring Boot REST Backend** (`backend/`).
* **PostgreSQL + PostGIS Schema & Spatial Seed Data** (`database/`).
* **17 Automated Regression Test Suites** (`tests/`).
* **Academic Research Paper Manuscript** (`research/LAND_XAI_RESEARCH_PAPER.md`).
* **Operational Scripts & Benchmarks** (`scripts/`).
* **One-Click Native Windows Launchers** (`start.bat`, `scripts/start_system.ps1`).

---

## 2. Extracting the Project

### On Windows:
1. Navigate to `C:\Users\Admin\.gemini\antigravity\scratch\` in Windows File Explorer.
2. Right-click on `LAND-XAI.zip` and select **Extract All...**.
3. Choose your desired extraction folder (e.g., `C:\Projects\LAND-XAI` or `C:\Users\Admin\.gemini\antigravity\scratch\LAND-XAI`).
4. Click **Extract**.

---

## 3. Opening the Project in an IDE / Code Editor

### Visual Studio Code / Cursor / Antigravity IDE:
1. Open your code editor.
2. Go to **File** $\to$ **Open Folder...** (or press `Ctrl + K, Ctrl + O`).
3. Select the extracted `LAND-XAI` root directory.
4. Recommended Workspace setting: Set `LAND-XAI` as the active workspace root.

---

## 4. How to Start the System

You can run LAND-XAI using either the **One-Click Launcher** or by starting services individually.

### Method A: One-Click Startup (Recommended)

#### Option 1: Using Batch File
Double-click `start.bat` located in the project root:
```bat
start.bat
```

#### Option 2: Using PowerShell Script
Open a PowerShell terminal in the project root and execute:
```powershell
.\scripts\start_system.ps1
```
*This automatically checks dependencies, boots the Python FastAPI ML Service on port 8000, and starts the Vite React GIS Dashboard on port 3000.*

---

### Method B: Manual Service-by-Service Startup

#### 1. Start Python FastAPI ML & Analytical Service (Port 8000)
Open a terminal in the project root:
```powershell
cd ml-service
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
* **Status:** `http://localhost:8000/api/health`
* **Interactive Swagger UI:** `http://localhost:8000/docs`

#### 2. Start React Leaflet GIS Dashboard (Port 3000)
Open a second terminal in the project root:
```powershell
cd frontend
npm install   # (Only needed if node_modules is not present)
npm run dev -- --port 3000 --host 0.0.0.0
```
* **Dashboard URL:** `http://localhost:3000`

#### 3. Start Spring Boot Orchestration Backend (Port 8080, Optional)
Open a third terminal:
```powershell
cd backend
./mvnw spring-boot:run
```
* **Backend Health Check:** `http://localhost:8080/api/health`

---

## 5. Navigating the Interactive Web Application

Once the services are running, open your web browser to:

### 🗺️ GIS Dashboard: `http://localhost:3000`
* **Study Area Selector:** Click the sidebar dropdown to switch between **Karnataka State, Bengaluru Urban, Mysuru, Belagavi, Dakshina Kannada, Hubballi-Dharwad, Kalaburagi, and Shivamogga**. The Leaflet map smoothly animates (`map.flyTo`) to the chosen district.
* **Dual-Mode Time Slider:** Slide across 2022 $\to$ 2026 to view historical LULC transitions.
* **Data Cube Workstation (`/datacube`):** Inspect 12-band spectral trajectories and execute cloud-masking pipelines.
* **AI LULC Classification (`/lulc`):** Run point and 2D scene multi-model inference (Random Forest, XGBoost, Prithvi-EO).
* **Persistent Verification Audit (`/analysis`):** View 5-criteria qualification cards for monitoring stations.
* **Event Ledger & Memory Explorer (`/events`, `/memory`):** Audit permanent `KRL-NNNNNN` land-change events and topological neighbors.
* **Early Warning Alerts & SMS (`/alerts`):** Inspect active transformation alerts, view Haversine distance recipient matching, and trigger simulated SMS dispatches.
* **Zero-Hallucination AI Assistant (`/assistant`):** Ask natural language questions grounded in database facts.
* **Research Validation & Benchmarking (`/validation`):** View the live Pontius error decomposition, walk-forward backtesting tables, and ROC-AUC curve.

---

## 6. Running Verification Scripts & Benchmarks

Open a terminal in `LAND-XAI` root to run the automated testing and benchmarking tools:

### Run Full Regression Battery (17 Test Suites)
```powershell
python scripts/run_all_tests.py
```
*(All 17 suites pass with 100% verification across all 19 stages).*

### Run End-to-End Operational Showcase
```powershell
python scripts/demo_land_transformation.py
```
*(Executes all 8 operational stages in real time: Telemetry $\to$ Study Areas $\to$ Data Cube $\to$ Cascade Ingestion $\to$ 5-Stage Verification $\to$ Memory Audit $\to$ SMS Alert Dispatch $\to$ AI Assistant Query).*

### Run API Latency & Throughput Benchmark
```powershell
python scripts/benchmark_api_performance.py
```
*(Measures p50, p95 latencies and requests/second across 11 core analytical endpoints).*

---

## 7. Key Academic & Technical Documentation

* **Research Paper Manuscript:** [`research/LAND_XAI_RESEARCH_PAPER.md`](research/LAND_XAI_RESEARCH_PAPER.md)
* **Operational User Manual:** [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md)
* **Development Roadmap:** [`docs/DEVELOPMENT_PLAN.md`](docs/DEVELOPMENT_PLAN.md)
* **REST API Reference:** [`docs/API.md`](docs/API.md)
* **Research Methodology:** [`docs/RESEARCH_METHODOLOGY.md`](docs/RESEARCH_METHODOLOGY.md)
