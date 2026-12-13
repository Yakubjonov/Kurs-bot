"""Testlar uchun shu kompyuterdagi (127.0.0.1) vaqtinchalik HTTP server.

Internet emas, lekin haqiqiy HTTP: "sayt 500 qaytardi", "sayt javob bermadi" kabi
holatlarni haqiqiy saytlarga tegmasdan sinash uchun.
"""

import contextlib
from collections.abc import AsyncIterator, Awaitable, Callable

from aiohttp import web

Handler = Callable[[web.Request], Awaitable[web.StreamResponse]]


@contextlib.asynccontextmanager
async def local_server(handler: Handler, path: str = "/page/") -> AsyncIterator[str]:
    """Server ochadi, uning to'liq manzilini beradi va oxirida yopadi."""
    app = web.Application()
    app.router.add_get(path, handler)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)  # 0: bo'sh port tanlansin
    await site.start()
    host, port = runner.addresses[0][:2]
    try:
        yield f"http://{host}:{port}{path}"
    finally:
        await runner.cleanup()
