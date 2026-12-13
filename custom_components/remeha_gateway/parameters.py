"""Validate MQTT parameter changes and coalesce UI updates."""

import asyncio

from .parameter_catalog import PAGE_SIZE, PARAMETERS, USER
from .protocol import ProtocolError

BLOCK_SIZE = 16
BLOCKS_PER_PAGE = PAGE_SIZE // BLOCK_SIZE
FIRST_BLOCK = 0x14


class NumberWriteBuffer:
    """Apply the last value for one number after the controls have been idle."""

    def __init__(self, write, create_task, delay=2.0):
        self._write = write
        self._create_task = create_task
        self._delay = delay
        self._lock = asyncio.Lock()
        self._pending = None

    async def set_value(self, value):
        self._value = value
        self._deadline = asyncio.get_running_loop().time() + self._delay
        if self._pending is None:
            self._pending = self._create_task(self._flush())
        # All callers in this burst receive the result of the same transaction.
        await asyncio.shield(self._pending)

    async def _flush(self):
        async with self._lock:
            loop = asyncio.get_running_loop()
            while (remaining := self._deadline - loop.time()) > 0:
                await asyncio.sleep(remaining)
            value = self._value
            self._pending = None
            # New input now forms a second batch, after readback of this write.
            await self._write(value)

    def cancel_pending(self):
        """Discard queued input on removal, allowing an active write to finish."""
        if self._pending is not None:
            self._pending.cancel()
            self._pending = None


class WriteError(ProtocolError):
    """A write failed, with rollback either proved or uncertain."""

    def __init__(self, message, *, uncertain=False):
        super().__init__(message)
        self.uncertain = uncertain


def validate_changes(changes, level=USER):
    """Enforce the writable allowlist, selected level and raw bounds."""
    if not isinstance(changes, dict) or not changes:
        raise ValueError("Provide at least one parameter")
    for key, value in changes.items():
        parameter = PARAMETERS.get(key)
        if parameter is None or not parameter.write or parameter.level > level:
            raise ValueError(f"{key} is niet wijzigbaar op dit parameterniveau")
        minimum, maximum = parameter.limits or (0, len(parameter.choices) - 1)
        if type(value) is not int or not minimum <= value <= maximum:
            raise ValueError(f"{key} requires a whole number from {minimum} to {maximum}")
    page, *other_pages = {PARAMETERS[key].page for key in changes}
    if other_pages:
        raise ValueError("Wijzigingen mogen maar één parameterpagina tegelijk raken")
    return page
