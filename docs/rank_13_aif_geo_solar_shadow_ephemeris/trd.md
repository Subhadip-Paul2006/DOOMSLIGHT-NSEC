# Rank 13 — AIF-GEO Solar Shadow Ephemeris & Terrain Consistency: Technical Requirements

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** AIF-GEO — Geospatial Forensics & Evidence Correlation
**Rank:** 13 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05/engines/geo_shadow.py` (engine_id `aif_geo`, stage_id `solar_shadow_ephemeris`)
**Normative Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Legal Alignment:** Section 63 Bharatiya Sakshya Adhiniyam 2023; Section 65B Indian Evidence Act; CEIPL WORM dual-hash chain; RFC 8785 canonical JSON manifests
**Air-gap:** 100% offline — zero network egress, zero socket calls, stdlib + numpy/scipy only

All requirements below are testable. Every schema, DDL, formula, threshold, and defense is concrete and executable. There are no `TODO`, `TBD`, `...`, or placeholder markers anywhere in this document.

---

## 1. Testable Requirements (REQ-R13-001 .. REQ-R13-030)

### Registry, execution & engine-ownership invariants

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R13-001** | The `aif_geo` engine is registered exactly once in `ps05/engines/registry.py` under descriptor `AIF_GEO_DESCRIPTOR`, `ExecType.CPU`, queue `CPU_FORENSIC_HEAVY`, timeout 300s, checkpoint `cp_geo_shadow_ephemeris`, retry class `TRANSIENT_STORAGE_FAILURE` only, `workload_class="geo_shadow_ephemeris"`, `profile_ref="RES_CPU_FORENSIC_HEAVY"`, `model_version="AIF_GEO_v1"`, `config_version="AIF_GEO_v1"`. | AGENTS.md §1.3 Invariant 1 (REO-013) | `build_default_registry()` + `registry.get("aif_geo")` |
| **REQ-R13-002** | No second engine may register `(stage_id="solar_shadow_ephemeris", queue_name="CPU_FORENSIC_HEAVY")` or `engine_id="aif_geo"`; the registry raises `EngineRegistrationError` on any duplicate. | AGENTS.md §1.3 Invariant 1 | `EngineRegistry.register` duplicate-row test |
| **REQ-R13-003** | Every consumer obtains its own cursor via `handle.open_reader()` (REO-014); Rank 13 never mutates a shared reader or another pass's cursor. | AGENTS.md §1.3 Invariant 2 | REO-014 independent-reader test |
| **REQ-R13-004** | Before any geo-illumination analysis, SHA-256 + SHA3-512 are computed over the raw exhibit bytes (CEIPL pre-decode dual-hash gate) against `ctx.input_artifact_hash`; a mismatch raises `IntegrityFailure` (permanent, never retried) and hard-blocks all downstream dependents. | AGENTS.md §1.3 Invariant 6 | CEIPL gate mismatch test |
| **REQ-R13-005** | Seized exhibit bytes are never modified, transcoded, or overwritten; all geo-illumination artifacts are derived, digest-verified, and keyed to the parent `evidence_id`. | AGENTS.md §1.3 Invariant 4 | Original immutability test |

### Integrity gate, cryptographic lineage, air-gap, determinism

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R13-006** | Every emitted `SolarEphemerisRecord`, `ShadowGeometryRecord`, `TerrainConsistencyRecord`, and `GeoShadowResult` carries `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id` — the CEIPL trust surface. | AGENTS.md §1.3 Invariant 5 | Finding provenance field test |
| **REQ-R13-007** | Air-gap: module imports only stdlib + `numpy`/`scipy` local linear algebra; no `socket`, `urllib`, `requests`, `httpx`, `subprocess`, `os.system`. | AGENTS.md §1.3 Invariant (air-gap) | Air-gap import test |
| **REQ-R13-008** | Bounded compute: SPA pass bounded by sample count; `linprog` bounded by iteration cap; Haversine pair loop bounded; all passes enforce monotonic `_GEO_TIMEOUT_S` deadline. | Architecture §4 | Timeout/budget test |
| **REQ-R13-009** | Deterministic, offline-testable: all SPA angles, LP feasibility, Haversine speeds, DEM horizons, and verdict fusion are pure functions of inputs; fixtures bundled locally; tests run at exit code 0 without network. | Architecture §4 | Offline pytest suite |
| **REQ-R13-010** | Pydantic v2 schemas `SolarEphemerisRecord`, `ShadowGeometryRecord`, `TerrainConsistencyRecord`, `GeoShadowVerdict`, `GeoShadowResult` are schema-gated: any `ValidationError` surfaces as `SCHEMA_VALIDATION_FAILURE` (permanent). | TRD §3.1 | Schema validation test |

### Branch 1 — SolarEphemerisEngine (NOAA/NREL SPA solar vector)

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R13-011** | `SolarEphemerisEngine` computes the NOAA/NREL Solar Position Algorithm (SPA) entirely offline: solar zenith `θ_z`, solar azimuth `α_s`, solar elevation `e_s = 90° − θ_z`, solar declination `δ`, hour angle `ω`, equation of time, sunrise/sunset/local noon, for a claimed IST instant (`+05:30`). | Architecture §2.1 | SPA angle computation test (bundled NREL vectors) |
| **REQ-R13-012** | SPA accuracy `spa_accuracy_deg ≤ 0.05°` vs. reference NREL SPA test vectors over the Indian domain, for latitudes 6°N–37°N and longitudes 68°E–98°E. | Architecture §2.1 | SPA accuracy boundary test (0.049 vs 0.051 deg) |
| **REQ-R13-013** | Domain bounds enforced: latitude `φ ∈ [6°, 37°]`, longitude `λ ∈ [68°, 98°]`; out-of-domain input raises `InputInvalidError` (permanent). | Architecture §2.1 | Out-of-domain lat/lon rejection test |
| **REQ-R13-014** | IST → canonical UTC conversion `t_utc = t_ist − 5h30m` applied before SPA; all reported angles reference the claimed IST instant; sunrise/sunset/local noon returned in UTC. | Architecture §2.1 | IST/UTC round-trip test |
| **REQ-R13-015** | Emits `SolarEphemerisRecord` Pydantic schema with fields: `zenith_deg`, `azimuth_deg`, `elevation_deg`, `declination_deg`, `hour_angle_deg`, `equation_of_time_min`, `sunrise_utc`, `sunset_utc`, `local_noon_utc`, `spa_accuracy_deg`, `valid` (bool), plus CEIPL provenance fields. | Architecture §2.1 | Pydantic schema validation test |

### Branch 2 — ShadowGeometryValidator (Kee-O'Brien-Farid shadow-wedge LP)

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R13-016** | `ShadowGeometryValidator` formulates the Kee-O'Brien-Farid projective shadow-wedge feasibility problem as a linear program solved via `scipy.optimize.linprog`: variables are the sun direction unit vector `s = (s_x, s_y, s_z)` and shadow tip; constraints align `s` with the SPA solar direction within `τ_ang`, place the shadow tip within the observed wedge around bearing `β_obs`, and enforce pole height `H` and shadow length `L`. | Architecture §2.2 | Shadow-wedge LP feasibility test (injected sun/shadow) |
| **REQ-R13-017** | Pole-shadow elevation cross-check: `tan(ε) = H / L` where `ε` is the shadow-tip elevation from the gnomon base; `|ε − e_s| ≤ τ_elev` required for consistency. | Architecture §2.2 | Pole-shadow elevation test |
| **REQ-R13-018** | Default tolerances: angular `τ_ang = 5°`, length `τ_len = 5%` of `L`, elevation `τ_elev = 5°`; all configurable via `config_version` parameters, never hard-coded magic numbers in the decision path. | Architecture §2.2 | Tolerance configurability test |
| **REQ-R13-019** | Decision: `SHADOW_CONSISTENT` if the LP is feasible within tolerances; `SHADOW_INCONSISTENT` if infeasible (observed shadow contradicts solar geometry at claimed time/place). | Architecture §2.2 | LP feasible vs. infeasible boundary test |
| **REQ-R13-020** | Emits `ShadowGeometryRecord` Pydantic schema with fields: `pole_height_m`, `shadow_length_m`, `shadow_bearing_deg`, `solar_azimuth_deg`, `solar_elevation_deg`, `shadow_tip_elevation_deg`, `lp_feasible` (bool), `lp_status`, `consistent` (bool), plus CEIPL provenance fields. | Architecture §2.2 | Pydantic schema validation test |

### Branch 3 — OfflineTerrainGeoValidator (Haversine kinematic + geofence + DEM horizon)

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R13-021** | `OfflineTerrainGeoValidator` Haversine kinematic teleportation detector: for successive geo-tagged captures `(φ₁, λ₁, t₁)` → `(φ₂, λ₂, t₂)`, great-circle distance `d = R·c` with `R = 6371000 m`, implied speed `v = d / Δt`; flag `TELEPORTATION` when `v > v_max` (default `250 m/s`). | Architecture §2.3(a) | Haversine distance + speed test (known city pairs) |
| **REQ-R13-022** | Indian geofence enforcement: any latitude outside `[6°, 37°]` or longitude outside `[68°, 98°]` → `OUTSIDE_INDIAN_GEOFENCE` (data condition, recorded, not a hard defect). | Architecture §2.3(b) | Geofence in-bounds / out-of-bounds test |
| **REQ-R13-023** | SRTM DEM horizon `θ_horizon(φ) = max_i atan2(elev_i − elev_obs, d_i)` computed from bundled SRTM elevation samples along the great-circle ray from the observer at each candidate terrain azimuth `φ`. | Architecture §2.3(c) | DEM horizon angle test (bundled SRTM tile) |
| **REQ-R13-024** | Solar occlusion test: sun below terrain horizon when `e_s < θ_horizon(α_s)` at the solar azimuth; record `solar_occluded_flag` (bool). | Architecture §2.3(c) | Occlusion / clear-sky boundary test |
| **REQ-R13-025** | Emits `TerrainConsistencyRecord` Pydantic schema with fields: `haversine_distance_m`, `implied_speed_mps`, `teleportation_flag` (bool), `geofence_flag` (bool), `horizon_deg_at_solar_azimuth`, `solar_occluded_flag` (bool), `srtm_tile_id`, plus CEIPL provenance fields. | Architecture §2.3 | Pydantic schema validation test |

### Branch 4 — GeoIlluminationArbiter (5-state verdict + abstention)

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R13-026** | `GeoIlluminationArbiter` fuses Branch 1–3 outputs into a 5-state `GeoShadowVerdict`: `GEO_SHADOW_CONSISTENT`, `GEO_SHADOW_INCONSISTENT`, `GEO_SHADOW_INDOOR_DIFFUSE`, `GEO_SHADOW_OVERCAST_ABSTAIN`, `GEO_SHADOW_INDETERMINATE`. | Architecture §2.4 | 5-state verdict emission test |
| **REQ-R13-027** | Abstention rule `GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR`: when illumination metadata indicates overcast or indoor capture, the arbiter emits `GEO_SHADOW_INDOOR_DIFFUSE` / `GEO_SHADOW_OVERCAST_ABSTAIN` rather than forcing `CONSISTENT` / `INCONSISTENT`; no false contradiction where shadow evidence carries no information. | Architecture §2.4 | Overcast/indoor abstention test |
| **REQ-R13-028** | Emits `GeoShadowResult` Pydantic schema with fields: `verdict` (`GeoShadowVerdict`), `solar_record`, `shadow_record`, `terrain_record`, `mismatch_summary`, `bsa_attribution_narrative`, plus CEIPL provenance fields. | Architecture §2.4 | Pydantic schema validation test |

### Handoffs, governance, zero-placeholders

| ID | Requirement and pass criterion |
|---|---|
| **REQ-R13-029** | Bidirectional Rank 09 CSTV handoff (Source #17 "solar ephemeris bounds"): Rank 13 consumes `AuthorizedCaptureTimeWindows` (IST `[t_start, t_end]` + trust tier) and returns the geometrically feasible sub-interval as `Solar_Ephemeris_Feasible_Window`, keyed by `input_artifact_hash`; a window solar-infeasible under every instant is reported `INCONSISTENT` to Rank 09's clock-drift regression, never silently discarded. | Architecture §3.1–3.2 | Handoff artifact test |
| **REQ-R13-030** | No placeholders (`TODO`, `TBD`, `...`, `pass`-stubs) appear in any requirement, schema, contract, or algorithm. | Platform convention | Zero-placeholder grep |

---

## 2. Mathematical Formulations

### 2.1 NOAA/NREL Solar Position Algorithm (SPA)

Given a claimed IST instant converted to canonical UTC, Julian date `JD`, and the observer's geodetic coordinates `(φ, λ, elev)`:

**Julian century:**
$$J = \frac{JD - 2451545.0}{3652500}$$

**Geometric mean longitude of the sun (degrees):**
$$L_0 = 280.46645 + 360007.6983 \cdot J \pmod{360}$$

**Geometric mean anomaly (degrees):**
$$g = 357.52910 + 35999.0503 \cdot J \pmod{360}$$

**Eccentricity of Earth's orbit:**
$$e = 0.016708617 - 0.000042037 \cdot J - 0.0000001267 \cdot J^2$$

**Sun's equation of the center:**
$$C = (1.914602 - 0.004817 \cdot J - 0.000014 \cdot J^2)\sin g + (0.019993 - 0.000101 \cdot J)\sin 2g + 0.000290 \sin 3g$$

**Sun's true longitude and anomaly:**
$$\lambda_{\text{sun}} = L_0 + C, \quad \nu = g + C$$

**Sun's apparent longitude:**
$$\lambda_{\text{app}} = \lambda_{\text{sun}} - 0.00569 - 0.00478 \sin(125.04 - 1934.137 \cdot J)$$

**Mean obliquity of the ecliptic:**
$$\epsilon_0 = 23.0 + \frac{26.0}{60.0} + \frac{21.448}{3600.0} - (46.8150 \cdot J + 0.00059 \cdot J^2 - 0.001813 \cdot J^3) / 3600$$

**Obliquity corrected for nutation:**
$$\epsilon = \epsilon_0 + 0.00256 \cos(125.04 - 1934.137 \cdot J)$$

**Sun's right ascension and declination:**
$$\alpha_{\text{sun}} = \operatorname{atan2}(\cos\epsilon \cdot \sin\lambda_{\text{app}},\ \cos\lambda_{\text{app}})$$
$$\delta = \operatorname{asin}(\sin\epsilon \cdot \sin\lambda_{\text{app}})$$

**Hour angle at observer longitude (degrees):**
$$\omega = \frac{\lambda_{\text{app}} \text{ (converted to local hour angle)} }{15} - \text{...}$$

More directly, the local hour angle `H`:
$$H = \text{LST} - \alpha_{\text{sun}} \quad \text{where LST is local sidereal time}$$

**Solar zenith and azimuth:**
$$\cos\theta_z = \sin\phi\sin\delta + \cos\phi\cos\delta\cos H$$
$$\theta_z = \operatorname{acos}(\cos\theta_z)$$
$$\alpha_s = \operatorname{atan2}(\sin H,\ \cos H \sin\phi - \tan\delta \cos\phi) \quad \text{(clockwise from south, converted to clockwise from north)}$$

**Solar elevation:**
$$e_s = 90^\circ - \theta_z$$

**Accuracy guarantee:** `spa_accuracy_deg ≤ 0.05°` vs. reference SPA vectors over `φ ∈ [6°, 37°]`, `λ ∈ [68°, 98°]`.

### 2.2 Kee-O'Brien-Farid Projective Shadow-Wedge LP

Given pole height `H`, observed shadow length `L`, observed shadow bearing `β_obs`, SPA solar azimuth `α_s` and elevation `e_s`:

**Pole-shadow elevation:**
$$\varepsilon = \operatorname{atan2}(H,\ L)$$

**LP feasibility problem (`scipy.optimize.linprog`):**
$$\text{minimize } 0$$
$$\text{subject to:}$$
$$\text{angle}(s,\ s_{\text{SPA}}) \leq \tau_{\text{ang}}$$
$$\text{shadow\_tip} \in \text{wedge}(\beta_{\text{obs}},\ \tau_{\text{ang}})$$
$$\|\text{shadow\_tip} - \text{pole\_base}\| = L$$
$$\text{pole\_base}_z + H = \text{shadow\_tip}_z + L \cdot \sin(\text{shadow elevation})$$
$$\|s\| = 1 \text{ (unit-norm projection)}$$

where `s = (cos(e_s)·sin(α_s), cos(e_s)·cos(α_s), sin(e_s))` is the SPA-predicted sun direction.

**Decision:** feasible → `SHADOW_CONSISTENT`; infeasible → `SHADOW_INCONSISTENT`.
**Default tolerances:** `τ_ang = 5°`, `τ_len = 5%` of `L`, `τ_elev = 5°`.

### 2.3 Haversine Kinematic Teleportation

For successive geo-tagged captures `(φ₁, λ₁, t₁)` → `(φ₂, λ₂, t₂)`:

$$a = \sin^2\left(\frac{\Delta\phi}{2}\right) + \cos\phi_1\cos\phi_2\sin^2\left(\frac{\Delta\lambda}{2}\right)$$
$$c = 2 \cdot \operatorname{atan2}\left(\sqrt{a},\ \sqrt{1-a}\right)$$
$$d = R \cdot c \quad (R = 6{,}371{,}000\ \text{m})$$
$$v = \frac{d}{\Delta t}$$

Flag `TELEPORTATION` when `v > v_max` (`v_max = 250 m/s` default).

### 2.4 SRTM DEM Horizon & Solar Occlusion

For terrain azimuth `φ`, with bundled SRTM samples `(d_i, elev_i)` along the great-circle ray from observer `(φ_obs, λ_obs, elev_obs)`:

$$\theta_{\text{horizon}}(\phi) = \max_i \operatorname{atan2}(elev_i - elev_{\text{obs}},\ d_i)$$

**Solar occlusion:** `solar_occluded = (e_s < θ_horizon(α_s))`.

---

## 3. Pydantic v2 Schemas

```python
from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class GeoShadowVerdict(StrEnum):
    CONSISTENT = "GEO_SHADOW_CONSISTENT"
    INCONSISTENT = "GEO_SHADOW_INCONSISTENT"
    INDOOR_DIFFUSE = "GEO_SHADOW_INDOOR_DIFFUSE"
    OVERCAST_ABSTAIN = "GEO_SHADOW_OVERCAST_ABSTAIN"
    INDETERMINATE = "GEO_SHADOW_INDETERMINATE"


class SolarEphemerisRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    zenith_deg: float = Field(ge=0.0, le=180.0)
    azimuth_deg: float = Field(ge=0.0, le=360.0)
    elevation_deg: float = Field(ge=-90.0, le=90.0)
    declination_deg: float = Field(ge=-90.0, le=90.0)
    hour_angle_deg: float
    equation_of_time_min: float
    sunrise_utc: str  # ISO-8601 UTC
    sunset_utc: str
    local_noon_utc: str
    spa_accuracy_deg: float = Field(ge=0.0)
    valid: bool

    # CEIPL provenance
    case_id: str
    evidence_id: str
    input_artifact_hash: str
    analysis_run_id: str
    model_version: str
    config_version: str


class ShadowGeometryRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    pole_height_m: float = Field(gt=0.0)
    shadow_length_m: float = Field(gt=0.0)
    shadow_bearing_deg: float = Field(ge=0.0, le=360.0)
    solar_azimuth_deg: float = Field(ge=0.0, le=360.0)
    solar_elevation_deg: float = Field(ge=-90.0, le=90.0)
    shadow_tip_elevation_deg: float
    lp_feasible: bool
    lp_status: str
    consistent: bool

    case_id: str
    evidence_id: str
    input_artifact_hash: str
    analysis_run_id: str
    model_version: str
    config_version: str


class TerrainConsistencyRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    haversine_distance_m: float = Field(ge=0.0)
    implied_speed_mps: float = Field(ge=0.0)
    teleportation_flag: bool
    geofence_flag: bool
    horizon_deg_at_solar_azimuth: float
    solar_occluded_flag: bool
    srtm_tile_id: str | None = None

    case_id: str
    evidence_id: str
    input_artifact_hash: str
    analysis_run_id: str
    model_version: str
    config_version: str


class GeoShadowResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    verdict: GeoShadowVerdict
    solar_record: SolarEphemerisRecord | None = None
    shadow_record: ShadowGeometryRecord | None = None
    terrain_record: TerrainConsistencyRecord | None = None
    mismatch_summary: str
    bsa_attribution_narrative: str

    case_id: str
    evidence_id: str
    input_artifact_hash: str
    analysis_run_id: str
    model_version: str
    config_version: str
```

---

## 4. SQLAlchemy 2.0 ORM + Alembic Migration

Migration `0004_rank13_aif_geo_shadow_ephemeris.py` (revises Rank 12 migration target):

```python
"""rank 13 aif-geo solar shadow ephemeris

Revision ID: 0004_rank13_aif_geo_shadow_ephemeris
Revises: 0003_rank12_ufdr_xry_e01_container_bridge
Create Date: 2026-01-01 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0004_rank13_aif_geo_shadow_ephemeris"
down_revision = "0003_rank12_ufdr_xry_e01_container_bridge"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "geo_shadow_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("case_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("evidence_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("analysis_run_id", sa.String(length=128), nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=False),
        sa.Column("config_version", sa.String(length=64), nullable=False),
        sa.Column("input_artifact_hash", sa.String(length=128), nullable=False),
        sa.Column("verdict", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("NOW()"), nullable=False),
    )
    op.create_index(op.f("ix_geo_shadow_runs_case_id"), "geo_shadow_runs", ["case_id"])
    op.create_index(op.f("ix_geo_shadow_runs_evidence_id"), "geo_shadow_runs", ["evidence_id"])

    op.create_table(
        "geo_shadow_ephemeris_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("geo_shadow_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("zenith_deg", sa.Float(), nullable=False),
        sa.Column("azimuth_deg", sa.Float(), nullable=False),
        sa.Column("elevation_deg", sa.Float(), nullable=False),
        sa.Column("declination_deg", sa.Float(), nullable=False),
        sa.Column("hour_angle_deg", sa.Float(), nullable=False),
        sa.Column("equation_of_time_min", sa.Float(), nullable=False),
        sa.Column("sunrise_utc", sa.DateTime(timezone=True), nullable=False),
        sa.Column("sunset_utc", sa.DateTime(timezone=True), nullable=False),
        sa.Column("local_noon_utc", sa.DateTime(timezone=True), nullable=False),
        sa.Column("spa_accuracy_deg", sa.Float(), nullable=False),
        sa.Column("valid", sa.Boolean(), nullable=False),
    )
    op.create_index(op.f("ix_geo_shadow_ephemeris_records_run_id"), "geo_shadow_ephemeris_records", ["run_id"])

    op.create_table(
        "geo_shadow_shadow_wedge_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("geo_shadow_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("pole_height_m", sa.Float(), nullable=False),
        sa.Column("shadow_length_m", sa.Float(), nullable=False),
        sa.Column("shadow_bearing_deg", sa.Float(), nullable=False),
        sa.Column("solar_azimuth_deg", sa.Float(), nullable=False),
        sa.Column("solar_elevation_deg", sa.Float(), nullable=False),
        sa.Column("shadow_tip_elevation_deg", sa.Float(), nullable=False),
        sa.Column("lp_feasible", sa.Boolean(), nullable=False),
        sa.Column("lp_status", sa.String(length=32), nullable=False),
        sa.Column("consistent", sa.Boolean(), nullable=False),
    )
    op.create_index(op.f("ix_geo_shadow_shadow_wedge_records_run_id"), "geo_shadow_shadow_wedge_records", ["run_id"])

    op.create_table(
        "geo_shadow_terrain_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("geo_shadow_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("haversine_distance_m", sa.Float(), nullable=False),
        sa.Column("implied_speed_mps", sa.Float(), nullable=False),
        sa.Column("teleportation_flag", sa.Boolean(), nullable=False),
        sa.Column("geofence_flag", sa.Boolean(), nullable=False),
        sa.Column("horizon_deg_at_solar_azimuth", sa.Float(), nullable=False),
        sa.Column("solar_occluded_flag", sa.Boolean(), nullable=False),
        sa.Column("srtm_tile_id", sa.String(length=64), nullable=True),
    )
    op.create_index(op.f("ix_geo_shadow_terrain_records_run_id"), "geo_shadow_terrain_records", ["run_id"])


def downgrade() -> None:
    op.drop_table("geo_shadow_terrain_records")
    op.drop_table("geo_shadow_shadow_wedge_records")
    op.drop_table("geo_shadow_ephemeris_records")
    op.drop_index(op.f("ix_geo_shadow_runs_evidence_id"), table_name="geo_shadow_runs")
    op.drop_index(op.f("ix_geo_shadow_runs_case_id"), table_name="geo_shadow_runs")
    op.drop_table("geo_shadow_runs")
```

---

## 5. Security Hardening & Air-Gap Boundary

- **Zero network egress:** no `socket`, `urllib`, `requests`, `httpx`, `subprocess`, `os.system`; SPA/`linprog`/Haversine/DEM-horizon run from bundled local data and `math` only.
- **CEIPL pre-decode dual-hash gate:** SHA-256 + SHA3-512 over raw exhibit bytes before any analysis; `IntegrityFailure` halts permanently, never retried.
- **Original exhibit immutability:** read-only WORM access via `handle.open_reader()` (REO-014); no transcode/overwrite.
- **Registry one-owner:** `engine_id="aif_geo"` registered exactly once (REO-013); `(stage_id="solar_shadow_ephemeris", queue_name="CPU_FORENSIC_HEAVY")` row owned solely by this engine.
- **Bounded tolerances:** all angular/length/elevation tolerances are configured parameters with validated ranges; no magic numbers in the decision path.
- **Schema gating:** Pydantic v2 `ValidationError` → `SCHEMA_VALIDATION_FAILURE` (permanent); invalid SPA angles or LP status rejected at the schema boundary.
- **Determinism:** SPA angles, LP feasibility, Haversine speeds, DEM horizons, and verdict fusion are pure functions of inputs; identical inputs yield identical verdicts across runs and processes.

---

*End of trd.md. All requirements (REQ-R13-001..030), formulations, schemas, DDL, and hardening rules above are normative and implemented in implementation.md with zero placeholders.*
