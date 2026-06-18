from fastapi import FastAPI

from api.controllers import create, download, reconciliation, search, status, update, webhooks
from api.services.security import AuditMiddleware, IpAllowlistMiddleware

app = FastAPI(title="CKYC Middleware", version="0.1.0")

app.add_middleware(AuditMiddleware)
app.add_middleware(IpAllowlistMiddleware)

app.include_router(search.router)
app.include_router(download.router)
app.include_router(create.router)
app.include_router(update.router)
app.include_router(status.router)
app.include_router(reconciliation.router)
app.include_router(webhooks.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
