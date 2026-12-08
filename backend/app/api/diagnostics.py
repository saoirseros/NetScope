from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.services.dns import DNSResolutionError, resolve_hostname, validate_hostname
from app.services.report import DiagnosticReport, create_diagnostic_report
from app.services.tcp import TCPCheckResult, check_tcp_connectivity

router = APIRouter(prefix="/diagnostics", tags=["diagnostics"])


class DNSLookupResponse(BaseModel):
    hostname: str
    addresses: list[str]


class TCPConnectivityResponse(BaseModel):
    hostname: str
    port: int
    reachable: bool
    latency_ms: float
    error: str | None


class TCPReportSummary(BaseModel):
    port: int
    reachable: bool
    latency_ms: float
    error: str | None


class DiagnosticReportResponse(BaseModel):
    hostname: str
    resolved_addresses: list[str]
    tcp: TCPReportSummary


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


@router.get("/tcp", response_model=TCPConnectivityResponse)
def tcp_connectivity(
    hostname: Annotated[str, Query(min_length=1, max_length=253)],
    port: Annotated[int, Query(ge=1, le=65535)],
) -> TCPConnectivityResponse:
    try:
        result: TCPCheckResult = check_tcp_connectivity(hostname, port)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return TCPConnectivityResponse(
        hostname=result.hostname,
        port=result.port,
        reachable=result.reachable,
        latency_ms=result.latency_ms,
        error=result.error,
    )


@router.get("/report", response_model=DiagnosticReportResponse)
def diagnostic_report(
    hostname: Annotated[str, Query(min_length=1, max_length=253)],
    port: Annotated[int, Query(ge=1, le=65535)],
) -> DiagnosticReportResponse:
    try:
        report: DiagnosticReport = create_diagnostic_report(hostname, port)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except DNSResolutionError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return DiagnosticReportResponse(
        hostname=report.hostname,
        resolved_addresses=report.resolved_addresses,
        tcp=TCPReportSummary(
            port=report.tcp_result.port,
            reachable=report.tcp_result.reachable,
            latency_ms=report.tcp_result.latency_ms,
            error=report.tcp_result.error,
        ),
    )
