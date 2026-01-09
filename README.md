# NeuroOS Backend - Django Implementation

This project is a high-performance backend for the NeuroOS ecosystem, built with Django and Django REST Framework. It implements a robust task marketplace and financial system with advanced features like idempotency, audit logging, and specialized state machines.

## Project Architecture & Applications

The system is composed of several specialized applications, categorized into Core Apps and Support/Infrastructure Apps.

### Core Applications

- **`tasks`**: The heart of the marketplace. Manages the lifecycle of tasks (Feed, Take, Submit, Review) and defines the custom `User` model with RBAC (System, Admin, Executor).
- **`wallet`**: Manages user finances. Handles real-time balance tracking (`available` vs `pending`), withdrawal requests, and administrative payout flows.
- **`news`**: A dedicated system for publishing announcements and news updates to the user base via a public API feed.
- **`authentication`**: Provides secure access control using JWT (SimpleJWT) and specialized Telegram-based authentication logic.

### Support & Infrastructure Applications

- **`idempotencykey`**: Middleware that ensures requests are processed exactly once. It protects against duplicate submissions by hashing request data and caching responses.
- **`audit`**: Tracks and logs all critical system actions (e.g., balance updates, state changes) to a permanent audit trail for security and compliance.
- **`apps.task_state_machine`**: A specialized engine that governs the valid transitions of a task's state, preventing illegal workflow movements.
- **`product_defenation`**: A configuration layer for defining technical specs and business rules for various task types and financial products.
- **`api_errors`**: Centralizes error handling. Maintains a catalog of standardized error codes and messages for the entire platform.
- **`finance`**: Provides the low-level accounting logic and ledger services required for precise financial calculations.
- **`ledger_wallet`**: Implements a strict double-entry ledger system for high-integrity financial tracking and auditability.
- **`concurrency`**: Contains utilities and logic to handle high-concurrency scenarios and prevent race conditions in data updates.
- **`data_model`**: Serves as a shared repository for data structures and models used cross-functionally across the platform.
- **`order`**: Manages high-level "orders" or batches that can group multiple underlying tasks or transactions.

## Getting Started

### API Documentation
The API is fully documented using Swagger/OpenAPI. Once the server is running, you can access the documentation at:
- **Swagger UI**: `http://127.0.0.1:8000/swagger/`
- **ReDoc**: `http://127.0.0.1:8000/redoc/`

### Running the Project
1. Activate the virtual environment: `source venv/bin/activate`
2. Run migrations: `python manage.py migrate`
3. Start the server: `python manage.py runserver`

### Testing
Run the test suite using `pytest`:
```bash
pytest
```
