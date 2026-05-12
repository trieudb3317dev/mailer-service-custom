# exceptions/database.py
class DatabaseException(Exception):
    """Base class for database-related exceptions."""

    def __init__(self, message: str = "A database error occurred"):
        self.message = message
        super().__init__(self.message)


class DatabaseConnectionError(DatabaseException):
    """Raised when a connection to the database cannot be established."""

    def __init__(self, message: str = "Failed to connect to the database"):
        super().__init__(message)
