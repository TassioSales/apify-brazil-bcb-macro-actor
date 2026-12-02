"""Unit and schema tests for Brazil BCB Macro & FX Actor."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from src.main import BCB_SERIES, build_series_url, fetch_bcb_indicators, normalize_series_record

ROOT = Path(__file__).resolve().parents[1]


def test_actor_schemas_are_valid_json() -> None:
    actor_cfg = json.loads((ROOT / ".actor" / "actor.json").read_text(encoding="utf-8"))
    out_cfg = json.loads((ROOT / ".actor" / "output_schema.json").read_text(encoding="utf-8"))
    inp_cfg = json.loads((ROOT / ".actor" / "input_schema.json").read_text(encoding="utf-8"))
    ds_cfg = json.loads((ROOT / ".actor" / "dataset_schema.json").read_text(encoding="utf-8"))

    assert actor_cfg["actorSpecification"] == 1
    assert out_cfg["actorOutputSchemaVersion"] == 1
    assert inp_cfg["schemaVersion"] == 1
    assert "overview" in ds_cfg["views"]


def test_normalize_series_record_computes_delta() -> None:
    obs = [{"data": "01/12/2026", "valor": "5.50"}, {"data": "02/12/2026", "valor": "5.61"}]
    rec = normalize_series_record("USD_PTAX", BCB_SERIES["USD_PTAX"], obs, "https://example.com")
    assert rec is not None
    assert rec["latest_value"] == 5.61
    assert rec["prev_value"] == 5.50
    assert rec["pct_change"] == 2.0
    assert rec["observations_count"] == 2


def test_normalize_series_handles_empty_or_invalid() -> None:
    assert normalize_series_record("SELIC", BCB_SERIES["SELIC"], [], "https://x") is None
    assert normalize_series_record("SELIC", BCB_SERIES["SELIC"], [{"data": "01/12/2026", "valor": "N/A"}], "https://x") is None


@pytest.mark.asyncio
async def test_fetch_bcb_indicators_handles_mixed_responses() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if "bcdata.sgs.432" in str(request.url):
            return httpx.Response(200, json=[{"data": "01/12/2026", "valor": "13.75"}, {"data": "02/12/2026", "valor": "13.75"}])
        return httpx.Response(503, text="Service Unavailable")

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        rows = await fetch_bcb_indicators(series_keys=["SELIC", "IPCA"], last_n=3, client=client)

    assert len(rows) == 1
    assert rows[0]["indicator_key"] == "SELIC"
    assert rows[0]["latest_value"] == 13.75
    assert build_series_url(432, 1) == build_series_url(432, 2)
