import pytest
from app.domain.resilience import CircuitBreaker, CircuitOpenError, call_with_retry_and_cb


@pytest.mark.asyncio
async def test_circuit_breaker_abre_y_recupera():
    cb = CircuitBreaker(failure_threshold=2, recovery_timeout=0)

    async def fail_fn():
        raise ConnectionError("Servicio caído")

    with pytest.raises(ConnectionError):
        await call_with_retry_and_cb(cb, fail_fn, max_retries=0)
    assert cb.state == "CLOSED"

    with pytest.raises(ConnectionError):
        await call_with_retry_and_cb(cb, fail_fn, max_retries=0)
    assert cb.state == "OPEN"

    async def ok_fn():
        return {"autorizado": True}

    res = await call_with_retry_and_cb(cb, ok_fn, max_retries=0)
    assert res["autorizado"] is True
    assert cb.state == "CLOSED"


@pytest.mark.asyncio
async def test_circuit_breaker_rechaza_inmediato_cuando_abierto():
    cb = CircuitBreaker(failure_threshold=1, recovery_timeout=60)
    cb.record_failure()
    assert cb.state == "OPEN"

    async def should_not_run():
        raise AssertionError("No debe ejecutarse")

    with pytest.raises(CircuitOpenError):
        await call_with_retry_and_cb(cb, should_not_run, max_retries=0)
