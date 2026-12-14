"""Where everything lives. Every path the pipeline reads or writes comes from here.

One folder per product, named after its adapter:

    products/<product>/
      catalog/        what agents use: catalog.json, schema.json, CATALOG.md
      discovery/      how the actions were found: API spec, sign-in diagnosis, area map,
                      explorer reports, scrubbed traces, grouped endpoints, LLM synthesis
                      inputs and outputs, discovered.json
      verification/   how they were proven: lifecycle scenarios, fresh-agent tasks, replay and
                      agent runs, overlay.json (results merged into the catalog), report.md

Local state that must never be committed stays in gitignored folders:

    .auth/                       sessions and browser profiles (see auth/session.py)
    captures/raw/<product>/      raw traffic and agent transcripts, before scrubbing
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PROMPTS = Path("skills/discover-product/prompts")


@dataclass(frozen=True)
class ProductPaths:
    product: str
    root: Path = Path(".")

    @property
    def base(self) -> Path:
        return self.root / "products" / self.product

    # catalog/: the deliverable
    @property
    def catalog_dir(self) -> Path:
        return self.base / "catalog"

    @property
    def catalog(self) -> Path:
        return self.catalog_dir / "catalog.json"

    @property
    def schema(self) -> Path:
        return self.catalog_dir / "schema.json"

    @property
    def catalog_md(self) -> Path:
        return self.catalog_dir / "CATALOG.md"

    # discovery/: evidence of how actions were found
    @property
    def discovery(self) -> Path:
        return self.base / "discovery"

    @property
    def spec(self) -> Path:
        return self.discovery / "openapi.yml"

    @property
    def auth_diagnosis(self) -> Path:
        return self.discovery / "auth_diagnosis.json"

    @property
    def areas(self) -> Path:
        return self.discovery / "areas.json"

    @property
    def explore_dir(self) -> Path:
        return self.discovery / "explore"

    @property
    def traces(self) -> Path:
        return self.discovery / "traces"

    @property
    def flows(self) -> Path:
        return self.discovery / "flows.jsonl"

    @property
    def endpoints(self) -> Path:
        return self.discovery / "endpoints.json"

    @property
    def synthesis(self) -> Path:
        return self.discovery / "synthesis"

    @property
    def discovered(self) -> Path:
        return self.discovery / "discovered.json"

    @property
    def rejected(self) -> Path:
        return self.discovery / "rejected_endpoints.json"

    # verification/: evidence of what actually ran
    @property
    def verification(self) -> Path:
        return self.base / "verification"

    @property
    def overlay(self) -> Path:
        return self.verification / "overlay.json"

    @property
    def report(self) -> Path:
        return self.verification / "report.md"

    @property
    def scenarios(self) -> Path:
        return self.verification / "scenarios"

    @property
    def agent_tasks(self) -> Path:
        return self.verification / "agent_tasks"

    @property
    def cleanup(self) -> Path:
        return self.verification / "cleanup.json"

    @property
    def replay_runs(self) -> Path:
        return self.verification / "replay"

    @property
    def agent_runs(self) -> Path:
        return self.verification / "agent"

    # local, gitignored
    @property
    def raw(self) -> Path:
        return self.root / "captures" / "raw" / self.product


def paths(product: str, root: Path = Path(".")) -> ProductPaths:
    return ProductPaths(product, root)
