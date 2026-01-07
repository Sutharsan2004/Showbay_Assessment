# Smart Task Manager API

## 1. Problem Understanding & Assumptions 

### Interpretation
The assignment requires a robust REST API service acting as a bridge between a local database and an external API. I interpreted this as a system that not only stores data but *enriches* it using a third-party service upon creation.

### Use Case: "AI-Powered Task Manager" 
Users can submit tasks with descriptions. The system automatically calls an external "AI" service to generate a summary or metadata for that task before saving it to the database.

### Assumptions 
1.  **External API Reliability**: I assume the external API might be slow or flaky. I implemented a timeout of 5 seconds.
2.  **Mocking**: For the purpose of this assessment run-ability, the "External AI" is simulated using `httpbin.org`.
3.  **Authentication**: The prompt did not specify user auth, so the API is open. In a real-world scenario, I would implement OAuth2 with JWT.

## 2. Design Decisions 

### Database Schema 
I used **PostgreSQL** with **SQLModel** (SQLAlchemy wrapper).
* **Table `Task`**:
    * `id`: Primary Key.
    * `title`: Indexed for faster search operations.
    * `ai_summary`: Stores the data fetched from the external API.
    * `is_completed`: Boolean flag for task status.

### Project Structure 
I followed a **Layered Architecture**:
* `routers/`: (In `main.py` for simplicity here) handles HTTP requests.
* `services.py`: Encapsulates business logic involving external I/O.
* `schemas.py`: Handles Data Transfer Objects (DTOs) and Pydantic validation.
* `models.py`: Defines Database entities.

### Environment Variables
Create a `.env` file in the root directory with the following variables:

DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/taskdb
EXTERNAL_API_URL=[https://httpbin.org/anything](https://httpbin.org/anything)

### Validation Logic 
Pydantic is used strictly.
* **Request**: `TaskCreate` ensures titles are 3-100 chars and descriptions are >5 chars.
* **Response**: `TaskResponse` ensures we don't accidentally leak internal DB fields (like future audit logs) to the client.

### External API Design 
The logic is isolated in `services.py`. It uses `httpx` (async) to avoid blocking the main thread. It includes error handling (try/except) to return a fallback string ("Summary unavailable") if the external API is down, ensuring **Resilience** .

## 3. Solution Approach 
**Data Flow (POST /tasks/):**
1.  Client sends JSON `{"title": "...", "description": "..."}`.
2.  Pydantic validates the input format.
3.  `services.generate_ai_summary` is called asynchronously.
4.  The system awaits the response from the External API.
5.  The combined data (User Input + External API Result) is written to PostgreSQL.
6.  201 Created is returned to the user.

## 4. Error Handling Strategy 
* **Global Handler**: A custom exception handler in `main.py` catches unhandled exceptions and returns a generic 500 JSON response to prevent stack trace leakage .
* **HTTP Exceptions**: Specific 404 errors are raised when resources (like Task ID) are not found.
* **External Failures**: Network errors during the API call are caught, logged (simulated), and a default value is used so the user's "Save" operation doesn't fail just because the "Enhancement" service is down.

## 5. How to Run the Project 

### Prerequisites
* Docker & Docker Compose
* Python 3.10+

### Setup
1.  **Start Database**:
    ```bash
    docker-compose up -d
    ```
2.  **Create Virtual Env**:
    ```bash
    python -m venv venv
    source venv/bin/activate or venv\Scripts\activate on Windows
    ```
3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Run Server**:
    ```bash
    uvicorn app.main:app --reload
    ```
    Access Swagger docs at: `http://127.0.0.1:8000/docs` 

### Testing 
Run the Pytest suite (includes mocking of the external API):
```bash
pytest