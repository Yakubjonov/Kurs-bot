"""bot/services/scheduler.py uchun testlar (haqiqiy kutishsiz)."""

import asyncio

import pytest

from bot.services.scheduler import run_periodically, start_periodic, stop_task


class Stop(BaseException):
    """Soxta sleep shu bilan sikldan chiqaradi (cancel() o'rniga, test oddiy bo'lsin)."""


def fake_sleep(limit: int, sleeps: list[float]):
    async def sleep(seconds: float) -> None:
        sleeps.append(seconds)
        if len(sleeps) >= limit:
            raise Stop
    return sleep


def test_job_runs_immediately_then_every_interval() -> None:
    calls: list[int] = []
    sleeps: list[float] = []

    async def job() -> None:
        calls.append(len(sleeps))          # nechanchi pauzadan keyin chaqirilgani

    with pytest.raises(Stop):
        asyncio.run(run_periodically("test", job, 300, sleep=fake_sleep(3, sleeps)))

    assert calls == [0, 1, 2]              # birinchisi pauzasiz, darhol
    assert sleeps == [300, 300, 300]


def test_job_error_does_not_stop_the_task(caplog) -> None:
    calls = 0
    sleeps: list[float] = []

    async def job() -> None:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise RuntimeError("sayt ishlamadi")

    with pytest.raises(Stop):
        asyncio.run(run_periodically("banks", job, 60, sleep=fake_sleep(3, sleeps)))

    assert calls == 3
    assert "banks: fon vazifasida xato" in caplog.text
    assert "RuntimeError: sayt ishlamadi" in caplog.text


def test_start_and_stop_real_task(caplog) -> None:
    """Haqiqiy asyncio vazifasi: darhol ishlaydi, stop_task bilan toza to'xtaydi."""
    caplog.set_level("INFO")
    started = asyncio.Event()

    async def job() -> None:
        started.set()

    async def scenario() -> asyncio.Task:
        task = start_periodic("banks", job, interval=3600)
        await asyncio.wait_for(started.wait(), timeout=1)   # birinchi ish darhol bajarildi
        await stop_task(task)
        return task

    task = asyncio.run(scenario())
    assert task.done() and task.cancelled()
    assert "banks: fon vazifasi boshlandi" in caplog.text
    assert "banks: fon vazifasi to'xtadi" in caplog.text


def test_stop_while_job_is_running() -> None:
    """Ish bajarilayotgan paytda to'xtatilsa ham, vazifa tugaydi (ish oxirigacha kutilmaydi)."""
    finished = False

    async def slow_job() -> None:
        nonlocal finished
        await asyncio.sleep(3600)
        finished = True

    async def scenario() -> asyncio.Task:
        task = start_periodic("slow", slow_job, interval=60)
        await asyncio.sleep(0)            # vazifa ishga tushsin
        await stop_task(task)
        return task

    task = asyncio.run(asyncio.wait_for(scenario(), timeout=2))
    assert task.cancelled() and not finished


def test_stop_finished_task_is_safe() -> None:
    async def scenario() -> None:
        task = asyncio.create_task(asyncio.sleep(0))
        await task
        await stop_task(task)             # allaqachon tugagan: xato bermaydi

    asyncio.run(scenario())
