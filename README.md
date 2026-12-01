# ApolloTakeHome

This is a take home project for the Apollo Co-Op interview process.

Project is a REST API using Python, Flask, and SQLite. The application supports creating, retrieving, updating, and deleting vehicle records through HTTP requests.

## Requirements

Make sure the following are installed:

- Python 3
- pip

## Project Setup

### 1. Create a Virtual Environment

From the project root directory:

```bash
python -m venv .venv
```

On macOS or Linux, use `python3` if `python` is unavailable.

### 2. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Git Bash:**

```bash
source .venv/Scripts/activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

To verify the installed packages:

```bash
python -m pip list
```

## Running the Application

From the project root directory, run:

```bash
python run.py
```

The Flask application starts at:

```text
http://127.0.0.1:5000
```

The application uses SQLite to store vehicle records. The database is created automatically if it does not already exist.

## API Endpoints

| Method | Endpoint | Description | Status |
|---|---|---|---|
| GET | `/vehicle` | Retrieve all vehicles | 200 |
| POST | `/vehicle` | Create a new vehicle | 201 |
| GET | `/vehicle/<vin>` | Retrieve a vehicle by VIN | 200 |
| PUT | `/vehicle/<vin>` | Update vehicle information | 200 |
| DELETE | `/vehicle/<vin>` | Delete a vehicle | 204 |

## Testing the Application

### Automated Testing with pytest

Tests are located in the `tests` directory. Each test uses a temporary SQLite database to avoid modifying saved vehicle records.

From the project root directory, run:

```bash
python -m pytest -v tests/tests.py
```

The tests cover CRUD operations, input validation, HTTP error responses, and database behavior.

The Flask application does not need to be running when using pytest.

## Manual Testing with curl

Start the Flask application in one terminal and open a second terminal to send requests.

The following examples use a Tesla Model 3.

### Windows PowerShell

Set the API URL:

```powershell
$url = "http://127.0.0.1:5000/vehicle"
```

**1. GET — Retrieve All Vehicles**

```powershell
curl.exe -i $url
```

**2. POST — Create a Vehicle**

```powershell
$body = '{"manufacturer_name":"Tesla","description":"Electric sedan","horse_power":283,"model_name":"Model 3","model_year":2025,"purchase_price":38990.00,"fuel_type":"electric"}'
```

```powershell
$body | curl.exe -i -X POST --json "@-" $url
```

The response includes a generated VIN.

**3. GET — Retrieve a Vehicle by VIN**

Replace the VIN with the value returned by POST.

```powershell
$vin = "your-generated-vin"
curl.exe -i "$url/$vin"
```

**4. PUT — Update a Vehicle**

```powershell
$updated_body = '{"manufacturer_name":"Tesla","description":"Updated electric sedan","horse_power":300,"model_name":"Model 3","model_year":2025,"purchase_price":40990.00,"fuel_type":"electric"}'
```

```powershell
$updated_body | curl.exe -i -X PUT --json "@-" "$url/$vin"
```

**5. DELETE — Remove a Vehicle**

```powershell
curl.exe -i -X DELETE "$url/$vin"
```

### Git Bash / macOS / Linux

Set the API URL:

```bash
url="http://127.0.0.1:5000/vehicle"
```

**1. GET — Retrieve All Vehicles**

```bash
curl -i "$url"
```

**2. POST — Create a Vehicle**

```bash
body='{"manufacturer_name":"Tesla","description":"Electric sedan","horse_power":283,"model_name":"Model 3","model_year":2025,"purchase_price":38990.00,"fuel_type":"electric"}'
```

```bash
curl -i -X POST "$url" -H "Content-Type: application/json" -d "$body"
```

**3. GET — Retrieve a Vehicle by VIN**

Replace the VIN with the value returned by POST.

```bash
vin="your-generated-vin"
curl -i "$url/$vin"
```

**4. PUT — Update a Vehicle**

```bash
updated_body='{"manufacturer_name":"Tesla","description":"Updated electric sedan","horse_power":300,"model_name":"Model 3","model_year":2025,"purchase_price":40990.00,"fuel_type":"electric"}'
```

```bash
curl -i -X PUT "$url/$vin" -H "Content-Type: application/json" -d "$updated_body"
```

**5. DELETE — Remove a Vehicle**

```bash
curl -i -X DELETE "$url/$vin"
```

## Error Handling

| Status Code | Description |
|---|---|
| 400 | Invalid JSON, incorrect Content-Type, or invalid JSON structure |
| 404 | Vehicle not found |
| 422 | Missing fields, incorrect data types, or invalid vehicle values |
