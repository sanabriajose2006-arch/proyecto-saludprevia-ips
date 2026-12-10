import asyncio
import logging
import random
import time

logger = logging.getLogger("ips-bff.resilience")


class CircuitOpenError(RuntimeError):
    """Se lanza cuando el Circuit Breaker está en estado OPEN."""


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3, recovery_timeout: int = 15):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = "CLOSED"
        self.failures = 0
        self.opened_at = 0.0

    def allow_request(self) -> bool:
        if self.state == "CLOSED":
            return True
        if self.state == "OPEN":
            if (time.monotonic() - self.opened_at) >= self.recovery_timeout:
                self.state = "HALF-OPEN"
                logger.info("CircuitBreaker -> HALF-OPEN (probando recuperación)")
                return True
            return False
        return True

    def record_success(self) -> None:
        if self.state != "CLOSED":
            logger.info("CircuitBreaker -> CLOSED (servicio restablecido)")
        self.state = "CLOSED"
        self.failures = 0

    def record_failure(self) -> None:
        self.failures += 1
        if self.failures >= self.failure_threshold or self.state == "HALF-OPEN":
            self.state = "OPEN"
            self.opened_at = time.monotonic()
            logger.warning(f"CircuitBreaker -> OPEN (fallos={self.failures})")


async def call_with_retry_and_cb(cb: CircuitBreaker, fn, max_retries: int = 2):
    if not cb.allow_request():
        raise CircuitOpenError("Circuit Breaker abierto: servicio EPS temporalmente no disponible")

    last_exc = None
    for attempt in range(max_retries + 1):
        try:
            result = await fn()
            cb.record_success()
            return result
        except Exception as exc:
            last_exc = exc
            if attempt < max_retries:
                backoff = (0.1 * (2**attempt)) + random.uniform(0, 0.05)
                await asyncio.sleep(backoff)
    cb.record_failure()
    raise last_exc
