from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.services.dns import DNSResolutionError, resolve_hostname, validate_hostname

router = APIRouter(prefix="/diagnostics", tags=["diagnostics"])


class DNSLookupResponse(BaseModel):
    hostname: str
    addresses: list[str]


@router.get("/dns", response_model=DNSLookupResponse)
def dns_lookup(
    hostname: Annotated[str, Query(min_length=1, max_length=253)],
) -> DNSLookupResponse:
    try:
        normalized_hostname = validate_hostname(hostname)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        addresses = resolve_hostname(normalized_hostname)
    except DNSResolutionError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return DNSLookupResponse(hostname=normalized_hostname, addresses=addresses)
