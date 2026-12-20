from fastapi import Request


def get_db(request: Request):
    """Return the MongoDB database object created at application startup."""
    return request.app.state.db
