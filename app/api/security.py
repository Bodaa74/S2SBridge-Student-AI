from secrets import compare_digest
from fastapi import HTTPException, Request, Security
from fastapi.security import APIKeyHeader

header = APIKeyHeader(name="X-Service-Key", auto_error=False)

def require_service_key(request: Request, supplied: str | None = Security(header)):
    key = request.app.state.settings.service_api_key
    if key is None:
        return
    expected = key.get_secret_value()
    if not supplied or not compare_digest(supplied.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Unauthorized")
