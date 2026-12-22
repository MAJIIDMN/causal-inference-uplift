"""Repeat work on two threads."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import TypeVar

from joblib import Parallel, delayed
from threadpoolctl import threadpool_limits

T = TypeVar("T")
R = TypeVar("R")

WORKERS = 2


def each(work: Callable[[T], R], items: Iterable[T]) -> list[R]:
    """`[work(i) for i in items]`, in order.

    Threads, not processes: the models release the GIL while fitting, and a second process would
    need another 150 MB. One inner thread each, so the workers do not compete for cores.
    """
    with threadpool_limits(1):
        return Parallel(n_jobs=WORKERS, backend="threading")(delayed(work)(i) for i in items)
