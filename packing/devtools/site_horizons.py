"""Single-source per-page `max-n` horizon configuration for the Squares website.

Every surface that displays cases — the homepage atlas preview (`index.html`), the
dedicated Visual Atlas (`atlas.html`), the Frontier Survey (`frontier.html`), and the
interactive Workbench (`workbench/`) — reads its default case horizon, available ceiling,
and interactive `Range` toggle stops from `PAGE_HORIZONS`.

The homepage (`index.html`) and Visual Atlas (`atlas.html`) default to `1024`
(`EXTENDED_HORIZON_MAX_N`), clamping automatically to `KNOWN_BEST_CORPUS.last_n` (`324`)
whenever extended data is not wired so existing `1..324` builds remain unchanged. The
Frontier Survey (`frontier.html`) and Workbench (`workbench/`) retain `default_max_n = 324`
pending owner decision `think-vm2u` while offering `1..1024` via the Range toggle.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqpack.known_best import KNOWN_BEST_CORPUS

#: Conservative baseline horizon retained as the default pending owner decision `think-vm2u`.
DEFAULT_HORIZON_MAX_N = 324
#: Target extended horizon supported by the Phase 4 Canvas renderer and pose bundle.
EXTENDED_HORIZON_MAX_N = 1024
#: Standard interactive Range toggle stops (`1..324` and `1..1024`).
DEFAULT_RANGE_STOPS: tuple[int, ...] = (DEFAULT_HORIZON_MAX_N, EXTENDED_HORIZON_MAX_N)

#: Canonical site paths for each configured surface.
PAGE_PATHS: dict[str, str] = {
    "homepage": "index.html",
    "atlas": "atlas.html",
    "frontier": "frontier.html",
    "workbench": "workbench/",
}


@dataclass(frozen=True)
class PageHorizon:
    """Declarative case-horizon policy for one website surface."""

    page: str
    default_max_n: int
    available_max_n: int
    range_stops: tuple[int, ...]
    allow_toggle: bool

    def __post_init__(self) -> None:
        if not self.page:
            raise ValueError("page name must be nonempty")
        if self.default_max_n < 1:
            raise ValueError(f"default_max_n must be >= 1, got {self.default_max_n}")
        if self.available_max_n < 1:
            raise ValueError(f"available_max_n must be >= 1, got {self.available_max_n}")
        if any(stop < 1 for stop in self.range_stops):
            raise ValueError(f"range_stops must be positive integers, got {self.range_stops!r}")

    @property
    def toggle_visible(self) -> bool:
        """Whether the interactive Range chooser has multiple stops to switch between."""
        return self.allow_toggle and len(self.range_stops) > 1


#: Single-source per-page horizon policy.
#:
#: `homepage` and `atlas` default to `1024` (`EXTENDED_HORIZON_MAX_N`) while clamping
#: automatically via `resolve_page_horizon` to `<= available_max_n` (so `corpus = 324`
#: builds keep `324` with zero change, and `--available-max-n 1024` builds open directly
#: at `1..1024` with the `1..324` / `1..1024` Range toggle). `frontier` and `workbench`
#: remain at `324` until owner decision `think-vm2u`.
PAGE_HORIZONS: dict[str, PageHorizon] = {
    "homepage": PageHorizon(
        page="homepage",
        default_max_n=EXTENDED_HORIZON_MAX_N,
        available_max_n=EXTENDED_HORIZON_MAX_N,
        range_stops=DEFAULT_RANGE_STOPS,
        allow_toggle=True,
    ),
    "atlas": PageHorizon(
        page="atlas",
        default_max_n=EXTENDED_HORIZON_MAX_N,
        available_max_n=EXTENDED_HORIZON_MAX_N,
        range_stops=DEFAULT_RANGE_STOPS,
        allow_toggle=True,
    ),
    "frontier": PageHorizon(
        page="frontier",
        default_max_n=DEFAULT_HORIZON_MAX_N,
        available_max_n=EXTENDED_HORIZON_MAX_N,
        range_stops=DEFAULT_RANGE_STOPS,
        allow_toggle=True,
    ),
    "workbench": PageHorizon(
        page="workbench",
        default_max_n=DEFAULT_HORIZON_MAX_N,
        available_max_n=EXTENDED_HORIZON_MAX_N,
        range_stops=DEFAULT_RANGE_STOPS,
        allow_toggle=True,
    ),
}


def resolve_page_horizon(
    page: str,
    *,
    corpus_max_n: int | None = None,
    available_override: int | None = None,
) -> PageHorizon:
    """Resolve the effective horizon for `page` against the live corpus or an explicit ceiling.

    Reads `KNOWN_BEST_CORPUS.last_n` by default, clamps `default_max_n` to `<= available_max_n`,
    filters `range_stops` to `<= available_max_n` (always keeping `available_max_n` and the
    clamped default if absent), and exposes `toggle_visible` (`allow_toggle and len > 1`).
    """
    config = PAGE_HORIZONS[page]
    if available_override is not None:
        if available_override < 1:
            raise ValueError(f"available_override must be >= 1, got {available_override}")
        available = available_override
    else:
        corpus = KNOWN_BEST_CORPUS.last_n if corpus_max_n is None else corpus_max_n
        if corpus < 1:
            raise ValueError(f"corpus_max_n must be >= 1, got {corpus}")
        available = min(config.available_max_n, corpus)

    effective_default = min(config.default_max_n, available)
    effective_stops = tuple(
        sorted(
            {stop for stop in config.range_stops if 1 <= stop <= available}
            | {effective_default, available}
        )
    )
    return PageHorizon(
        page=config.page,
        default_max_n=effective_default,
        available_max_n=available,
        range_stops=effective_stops,
        allow_toggle=config.allow_toggle,
    )
