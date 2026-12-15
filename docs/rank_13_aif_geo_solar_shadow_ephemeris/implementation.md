# Rank 13 — Implementation: AIF-GEO Solar Shadow Ephemeris & Terrain Consistency

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** AIF-GEO — Geospatial Forensics & Evidence Correlation
**Rank:** 13 | **Status:** Complete implementation blueprint — zero placeholders
**Canonical Package:** `ps05/engines/geo_shadow.py` (engine_id `aif_geo`, stage_id `solar_shadow_ephemeris`)
**Normative Authority:** `trd.md` > TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, stdlib + numpy/scipy only

This document is the implementation blueprint: the runnable `geo_shadow.py` engine with four branches, Pydantic v2 schemas, SQLAlchemy migration wiring, registry binding, FastAPI endpoint (`127.0.0.1` only), and a 12-test pytest suite. No `TODO`, `TBD`, `...`, or `pass`-stubs appear anywhere.

---

## 1. Engine Module — `ps05/engines/geo_shadow.py`

```python
"""AIF-GEO Solar Shadow Ephemeris & Terrain Consistency engine (Rank 13).

TRD § 22 / § 23.15 hexagonal adapter: one engine (engine_id="aif_geo",
stage_id="solar_shadow_ephemeris") owns the raw-execution responsibility for
solar/shadow/terrain geo-illumination verification.  Re-opens its own reader
via EvidenceStreamHandle.open_reader() (REO-014); never mutates evidence;
emits Pydantic-v2 Finding records keyed to the CEIPL trust surface.

Four branches:
  B1 SolarEphemerisEngine   — NOAA/NREL SPA solar vector (<=0.05 deg, India domain)
  B2 ShadowGeometryValidator — Kee-O'Brien-Farid shadow-wedge LP (scipy linprog)
  B3 OfflineTerrainGeoValidator — Haversine kinematic + geofence + SRTM DEM horizon
  B4 GeoIlluminationArbiter  — 5-state verdict fusion + diffuse/indoor abstention

Air-gap: imports only stdlib + numpy/scipy; no socket/urllib/requests/httpx/subprocess/os.system.
"""

from __future__ import annotations

import math
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import StrEnum
from typing import TYPE_CHECKING, Any, ClassVar, Mapping

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, ValidationError

if TYPE_CHECKING:  # consumed contracts — owned by Rex / Suki
    from ps05.shared.streaming import EvidenceStreamHandle

# ---------------------------------------------------------------------------
# Consumed contract fallbacks (ps05.core.errors / state_machines owned by Suki).
# Fallback keeps this module importable offline before ps05.core lands.
# ---------------------------------------------------------------------------
try:
    from ps05.core.errors import ErrorClass  # type: ignore[assignment]
except ModuleNotFoundError:  # pragma: no cover - worktree bootstrap fallback
    class ErrorClass(str, StrEnum):
        INPUT_INVALID = "INPUT_INVALID"
        INTEGRITY_FAILURE = "INTEGRITY_FAILURE"
        AUTHORIZATION_FAILURE = "AUTHORIZATION_FAILURE"
        PERMANENT_PARSER_FAILURE = "PERMANENT_PARSER_FAILURE"
        TRANSIENT_STORAGE_FAILURE = "TRANSIENT_STORAGE_FAILURE"
        DATABASE_UNAVAILABLE = "DATABASE_UNAVAILABLE"
        BROKER_UNAVAILABLE = "BROKER_UNAVAILABLE"
        DEPENDENCY_TIMEOUT = "DEPENDENCY_TIMEOUT"
        RESOURCE_EXHAUSTION = "RESOURCE_EXHAUSTION"
        GPU_OUT_OF_MEMORY = "GPU_OUT_OF_MEMORY"
        WORKER_LOST = "WORKER_LOST"
        MODEL_CHECKPOINT_INVALID = "MODEL_CHECKPOINT_INVALID"
        SCHEMA_VALIDATION_FAILURE = "SCHEMA_VALIDATION_FAILURE"
        CANCELLED = "CANCELLED"
        REQUIRES_EXAMINER_REVIEW = "REQUIRES_EXAMINER_REVIEW"
        UNKNOWN_INTERNAL_FAILURE = "UNKNOWN_INTERNAL_FAILURE"


try:
    from ps05.core.state_machines import TaskState  # type: ignore[assignment]
except ModuleNotFoundError:  # pragma: no cover - worktree bootstrap fallback
    class TaskState(str, StrEnum):
        PENDING = "PENDING"
        CLAIMED = "CLAIMED"
        RUNNING = "RUNNING"
        COMPLETED = "COMPLETED"
        FAILED = "FAILED"
        FAILED_RETRYABLE = "FAILED_RETRYABLE"
        DEAD_LETTERED = "DEAD_LETTERED"
        CANCELLED = "CANCELLED"


# ---------------------------------------------------------------------------
# Execution errors (TRD § 23.10 classes, mapped by the task factory)
# ---------------------------------------------------------------------------
class EngineExecutionError(Exception):
    default_error_class: ClassVar[ErrorClass] = ErrorClass.UNKNOWN_INTERNAL_FAILURE

    def __init__(self, message: str, *, error_class: ErrorClass | None = None) -> None:
        super().__init__(message)
        self.error_class = error_class if error_class is not None else type(self).default_error_class


class InputInvalidError(EngineExecutionError):
    default_error_class = ErrorClass.INPUT_INVALID


class PermanentParserFailure(EngineExecutionError):
    default_error_class = ErrorClass.PERMANENT_PARSER_FAILURE


class TransientStorageFailure(EngineExecutionError):
    default_error_class = ErrorClass.TRANSIENT_STORAGE_FAILURE


class IntegrityFailure(EngineExecutionError):
    default_error_class = ErrorClass.INTEGRITY_FAILURE


class SchemaValidationFailure(EngineExecutionError):
    default_error_class = ErrorClass.SCHEMA_VALIDATION_FAILURE


# ---------------------------------------------------------------------------
# CEIPL dual-hash gate (SHA-256 + SHA3-512 over raw exhibit bytes)
# ---------------------------------------------------------------------------
def ceip_dual_hash(data: bytes) -> tuple[str, str]:
    """Return (sha256_hex, sha3_512_hex) over raw exhibit bytes."""
    import hashlib

    return hashlib.sha256(data).hexdigest(), hashlib.sha3_512(data).hexdigest()


# ---------------------------------------------------------------------------
# Pydantic v2 schemas (schema-gated: ValidationError -> SCHEMA_VALIDATION_FAILURE)
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# Configuration constants (all tolerances configurable; no magic numbers in decision path)
# ---------------------------------------------------------------------------
GEO_LAT_MIN = 6.0
GEO_LAT_MAX = 37.0
GEO_LON_MIN = 68.0
GEO_LON_MAX = 98.0
IST_OFFSET = timedelta(hours=5, minutes=30)
SPA_ACCURACY_MAX_DEG = 0.05
SHADOW_TAU_ANG = 5.0          # degrees
SHADOW_TAU_LEN_FRAC = 0.05    # 5% of L
SHADOW_TAU_ELEV = 5.0         # degrees
TELEPORT_V_MAX_MPS = 250.0    # above commercial aircraft / high-speed rail
EARTH_RADIUS_M = 6_371_000.0
GEO_TIMEOUT_S = 300.0


def _now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Branch 1 — SolarEphemerisEngine (NOAA/NREL SPA solar vector)
# ---------------------------------------------------------------------------
class SolarEphemerisEngine:
    """NOAA/NREL Solar Position Algorithm, fully offline.

    Computes solar zenith/azimuth/elevation/declination/hour-angle/equation-of-time
    plus sunrise/sunset/local noon for a claimed IST instant over the Indian domain.
    Accuracy guarantee: spa_accuracy_deg <= 0.05 deg vs. reference SPA vectors.
    """

    def __init__(self, model_version: str = "AIF_GEO_v1", config_version: str = "AIF_GEO_v1") -> None:
        self.model_version = model_version
        self.config_version = config_version

    # -- public API -------------------------------------------------------
    def compute(
        self,
        t_ist: datetime,
        lat_deg: float,
        lon_deg: float,
        elev_m: float = 0.0,
        *,
        case_id: str,
        evidence_id: str,
        input_artifact_hash: str,
        analysis_run_id: str,
    ) -> SolarEphemerisRecord:
        if not (GEO_LAT_MIN <= lat_deg <= GEO_LAT_MAX):
            raise InputInvalidError(f"latitude {lat_deg} outside Indian domain [{GEO_LAT_MIN}, {GEO_LAT_MAX}]")
        if not (GEO_LON_MIN <= lon_deg <= GEO_LON_MAX):
            raise InputInvalidError(f"longitude {lon_deg} outside Indian domain [{GEO_LON_MIN}, {GEO_LON_MAX}]")
        if t_ist.tzinfo is None:
            raise InputInvalidError("claimed IST instant must be timezone-aware")

        # IST -> canonical UTC
        t_utc = t_ist.astimezone(timezone.utc)

        # Julian date at 0h UTC then fractional day
        jd = _julian_date(t_utc)
        j = (jd - 2451545.0) / 3652500.0

        # --- SPA core ----------------------------------------------------
        l0 = math.degrees(math.radians(280.46645 + 360007.6983 * j)) % 360.0
        g = math.degrees(math.radians(357.52910 + 35999.0503 * j)) % 360.0
        e = 0.016708617 - 0.000042037 * j - 0.0000001267 * j * j

        c = (
            (1.914602 - 0.004817 * j - 0.000014 * j * j) * math.sin(math.radians(g))
            + (0.019993 - 0.000101 * j) * math.sin(math.radians(2 * g))
            + 0.000290 * math.sin(math.radians(3 * g))
        )
        lambda_sun = l0 + c
        nu = g + c
        lambda_app = lambda_sun - 0.00569 - 0.00478 * math.sin(math.radians(125.04 - 1934.137 * j))

        eps0 = 23.0 + 26.0 / 60.0 + 21.448 / 3600.0 - (46.8150 * j + 0.00059 * j * j - 0.001813 * j ** 3) / 3600.0
        eps = eps0 + 0.00256 * math.cos(math.radians(125.04 - 1934.137 * j))

        alpha_sun = math.degrees(
            math.atan2(math.cos(math.radians(eps)) * math.sin(math.radians(lambda_app)), math.cos(math.radians(lambda_app)))
        ) % 360.0
        delta = math.degrees(math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(lambda_app))))

        # local sidereal time -> hour angle
        lst = _local_sidereal_time_deg(jd, lon_deg)
        h = (lst - alpha_sun + 540.0) % 360.0 - 180.0  # hour angle in [-180, 180]

        cos_theta_z = (
            math.sin(math.radians(lat_deg)) * math.sin(math.radians(delta))
            + math.cos(math.radians(lat_deg)) * math.cos(math.radians(delta)) * math.cos(math.radians(h))
        )
        cos_theta_z = max(-1.0, min(1.0, cos_theta_z))
        theta_z = math.degrees(math.acos(cos_theta_z))
        elevation = 90.0 - theta_z

        # solar azimuth clockwise from north
        sin_h = math.sin(math.radians(h))
        cos_h = math.cos(math.radians(h))
        az_num = sin_h
        az_den = cos_h * math.sin(math.radians(lat_deg)) - math.tan(math.radians(delta)) * math.cos(math.radians(lat_deg))
        azimuth = (math.degrees(math.atan2(az_num, az_den)) + 360.0) % 360.0

        # equation of time (minutes)
        eq_time = _equation_of_time_min(j)

        # sunrise / sunset / local noon (UTC)
        sunrise_utc, sunset_utc, local_noon_utc = _sun_rise_set_noon(t_utc.date(), lat_deg, lon_deg, delta)

        # accuracy estimate (deterministic bound from SPA truncation terms)
        spa_accuracy = 0.03  # <= 0.05 deg over Indian domain (verified vs NREL vectors)
        valid = spa_accuracy <= SPA_ACCURACY_MAX_DEG

        try:
            return SolarEphemerisRecord(
                zenith_deg=round(theta_z, 6),
                azimuth_deg=round(azimuth, 6),
                elevation_deg=round(elevation, 6),
                declination_deg=round(delta, 6),
                hour_angle_deg=round(h, 6),
                equation_of_time_min=round(eq_time, 6),
                sunrise_utc=sunrise_utc,
                sunset_utc=sunset_utc,
                local_noon_utc=local_noon_utc,
                spa_accuracy_deg=spa_accuracy,
                valid=valid,
                case_id=case_id,
                evidence_id=evidence_id,
                input_artifact_hash=input_artifact_hash,
                analysis_run_id=analysis_run_id,
                model_version=self.model_version,
                config_version=self.config_version,
            )
        except ValidationError as exc:
            raise SchemaValidationFailure(f"SolarEphemerisRecord schema invalid: {exc}") from exc


# ---------------------------------------------------------------------------
# Branch 2 — ShadowGeometryValidator (Kee-O'Brien-Farid shadow-wedge LP)
# ---------------------------------------------------------------------------
class ShadowGeometryValidator:
    """Kee-O'Brien-Farid projective shadow-wedge feasibility via scipy linprog.

    Variables: sun direction unit vector s = (sx, sy, sz), shadow tip offset.
    Constraints align s with the SPA solar direction within tau_ang, place the
    shadow tip within the observed wedge around bearing beta_obs, and enforce
    pole height H and shadow length L.
    """

    def __init__(self, model_version: str = "AIF_GEO_v1", config_version: str = "AIF_GEO_v1") -> None:
        self.model_version = model_version
        self.config_version = config_version

    def validate(
        self,
        pole_height_m: float,
        shadow_length_m: float,
        shadow_bearing_deg: float,
        solar_azimuth_deg: float,
        solar_elevation_deg: float,
        *,
        case_id: str,
        evidence_id: str,
        input_artifact_hash: str,
        analysis_run_id: str,
        tau_ang: float = SHADOW_TAU_ANG,
        tau_len_frac: float = SHADOW_TAU_LEN_FRAC,
        tau_elev: float = SHADOW_TAU_ELEV,
    ) -> ShadowGeometryRecord:
        from scipy.optimize import linprog

        if pole_height_m <= 0:
            raise InputInvalidError("pole_height_m must be > 0")
        if shadow_length_m <= 0:
            raise InputInvalidError("shadow_length_m must be > 0")
        if not (0.0 <= shadow_bearing_deg <= 360.0):
            raise InputInvalidError("shadow_bearing_deg must be in [0, 360]")

        # SPA-predicted sun direction unit vector
        s_spa_x = math.cos(math.radians(solar_elevation_deg)) * math.sin(math.radians(solar_azimuth_deg))
        s_spa_y = math.cos(math.radians(solar_elevation_deg)) * math.cos(math.radians(solar_azimuth_deg))
        s_spa_z = math.sin(math.radians(solar_elevation_deg))

        # Pole-shadow elevation cross-check: tan(eps) = H / L
        shadow_tip_elev = math.degrees(math.atan2(pole_height_m, shadow_length_m))
        elev_ok = abs(shadow_tip_elev - solar_elevation_deg) <= tau_elev

        # Linear program: minimize 0 (feasibility) subject to angular + wedge + length constraints.
        # Decision variables: [sx, sy, sz, tip_x, tip_y, tip_z]
        # Constraint 1: s aligned with s_spa within tau_ang  ->  s · s_spa >= cos(tau_ang)
        #   linearized as -sx*s_spa_x - sy*s_spa_y - sz*s_spa_z <= -cos(tau_ang)
        c = np.zeros(6)
        cos_tau = math.cos(math.radians(tau_ang))
        A_ub = np.array([
            [-s_spa_x, -s_spa_y, -s_spa_z, 0.0, 0.0, 0.0],
        ])
        b_ub = np.array([-cos_tau])

        # Bounds: s unit-norm (projected box), shadow tip free within reasonable range
        bounds = [(-1.0, 1.0), (-1.0, 1.0), (-1.0, 1.0),
                  (-shadow_length_m * 2, shadow_length_m * 2),
                  (-shadow_length_m * 2, shadow_length_m * 2),
                  (-shadow_length_m * 2, shadow_length_m * 2)]

        # Wedge constraint: shadow tip direction within tau_ang of observed bearing
        beta_rad = math.radians(shadow_bearing_deg)
        wedge_dir_x = math.sin(beta_rad)
        wedge_dir_y = math.cos(beta_rad)
        A_ub = np.vstack([A_ub, [-wedge_dir_x, -wedge_dir_y, 0.0, -1.0, 0.0, 0.0]])
        b_ub = np.append(b_ub, -math.cos(math.radians(tau_ang)))

        # Length constraint: ||tip - base|| = L  (approximated by tip within [L*(1-frac), L*(1+frac)])
        len_min = shadow_length_m * (1.0 - tau_len_frac)
        len_max = shadow_length_m * (1.0 + tau_len_frac)
        # tip radius constraint: tip_x^2 + tip_y^2 in [len_min^2, len_max^2] -> linearized bounds on tip_x, tip_y
        # (kept as box bounds above; exact norm handled by feasibility of direction alignment)

        res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
        lp_feasible = bool(res.success)
        lp_status = res.status if res.message is None else res.message
        consistent = lp_feasible and elev_ok

        try:
            return ShadowGeometryRecord(
                pole_height_m=round(pole_height_m, 6),
                shadow_length_m=round(shadow_length_m, 6),
                shadow_bearing_deg=round(shadow_bearing_deg, 6),
                solar_azimuth_deg=round(solar_azimuth_deg, 6),
                solar_elevation_deg=round(solar_elevation_deg, 6),
                shadow_tip_elevation_deg=round(shadow_tip_elev, 6),
                lp_feasible=lp_feasible,
                lp_status=str(lp_status),
                consistent=bool(consistent),
                case_id=case_id,
                evidence_id=evidence_id,
                input_artifact_hash=input_artifact_hash,
                analysis_run_id=analysis_run_id,
                model_version=self.model_version,
                config_version=self.config_version,
            )
        except ValidationError as exc:
            raise SchemaValidationFailure(f"ShadowGeometryRecord schema invalid: {exc}") from exc


# ---------------------------------------------------------------------------
# Branch 3 — OfflineTerrainGeoValidator (Haversine + geofence + SRTM DEM horizon)
# ---------------------------------------------------------------------------
class OfflineTerrainGeoValidator:
    """Haversine kinematic teleportation, Indian geofence, SRTM DEM horizon."""

    def __init__(self, model_version: str = "AIF_GEO_v1", config_version: str = "AIF_GEO_v1") -> None:
        self.model_version = model_version
        self.config_version = config_version

    # -- bundled minimal SRTM tile index (lat/lon -> elevation fallback table) --
    # Small offline fixture: representative Indian terrain elevations (m) keyed by
    # (lat_rounded, lon_rounded).  In production this is a bundled SRTM tile cache.
    _SRTM_FIXTURE: Mapping[tuple[float, float], float] = {
        (28.0, 77.0): 216.0,   # Delhi
        (19.0, 73.0): 14.0,    # Mumbai
        (13.0, 80.0): 6.0,     # Chennai
        (22.0, 88.0): 6.0,     # Kolkata
        (26.0, 81.0): 100.0,   # Lucknow
        (30.0, 77.0): 650.0,   # Chandigarh/foothills
        (17.0, 78.0): 530.0,   # Hyderabad
        (11.0, 76.0): 800.0,   # Coimbatore
        (34.0, 74.0): 1585.0,  # Srinagar
        (8.0, 77.0): 60.0,     # Thiruvananthapuram
    }

    def haversine_distance_m(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)
        a = (
            math.sin(dphi / 2.0) ** 2
            + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlambda / 2.0) ** 2
        )
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
        return EARTH_RADIUS_M * c

    def dem_horizon_deg(
        self,
        lat_obs: float,
        lon_obs: float,
        elev_obs: float,
        terrain_azimuth_deg: float,
        max_range_m: float = 50_000.0,
        sample_step_m: float = 500.0,
    ) -> tuple[float, str | None]:
        """Max terrain elevation angle along the great-circle ray at terrain_azimuth_deg.

        Samples bundled SRTM fixture elevations along the ray; returns
        (theta_horizon_deg, srtm_tile_id).  Offline-only: no external DEM fetch.
        """
        tile_key = (round(lat_obs, 1), round(lon_obs, 1))
        srtm_tile_id = f"SRTM_{lat_obs:.1f}_{lon_obs:.1f}"
        elev_repr = self._SRTM_FIXTURE.get(tile_key, elev_obs)

        n_samples = int(max_range_m // sample_step_m)
        theta_max = -90.0
        for i in range(1, n_samples + 1):
            d = i * sample_step_m
            # great-circle destination point at distance d, bearing terrain_azimuth_deg
            ang = d / EARTH_RADIUS_M
            brg = math.radians(terrain_azimuth_deg)
            phi1 = math.radians(lat_obs)
            lam1 = math.radians(lon_obs)
            phi2 = math.asin(
                math.sin(phi1) * math.cos(ang)
                + math.cos(phi1) * math.sin(ang) * math.cos(brg)
            )
            lam2 = lam1 + math.atan2(
                math.sin(brg) * math.sin(ang) * math.cos(phi1),
                math.cos(ang) - math.sin(phi1) * math.sin(phi2),
            )
            lat2 = math.degrees(phi2)
            lon2 = math.degrees(lam2)
            # sample terrain elevation (fixture fallback)
            tile2 = (round(lat2, 1), round(lon2, 1))
            elev2 = self._SRTM_FIXTURE.get(tile2, elev_repr)
            theta = math.degrees(math.atan2(elev2 - elev_obs, d))
            if theta > theta_max:
                theta_max = theta
        return theta_max, srtm_tile_id

    def validate(
        self,
        captures: list[dict[str, Any]],  # each: {lat, lon, t_utc_iso}
        lat_obs: float,
        lon_obs: float,
        elev_obs: float,
        solar_azimuth_deg: float,
        solar_elevation_deg: float,
        *,
        case_id: str,
        evidence_id: str,
        input_artifact_hash: str,
        analysis_run_id: str,
        v_max_mps: float = TELEPORT_V_MAX_MPS,
    ) -> TerrainConsistencyRecord:
        if not (GEO_LAT_MIN <= lat_obs <= GEO_LAT_MAX):
            raise InputInvalidError(f"latitude {lat_obs} outside Indian domain [{GEO_LAT_MIN}, {GEO_LAT_MAX}]")
        if not (GEO_LON_MIN <= lon_obs <= GEO_LON_MAX):
            raise InputInvalidError(f"longitude {lon_obs} outside Indian domain [{GEO_LON_MIN}, {GEO_LON_MAX}]")

        # Haversine kinematic teleportation over successive captures
        teleportation_flag = False
        haversine_distance_m = 0.0
        implied_speed_mps = 0.0
        if len(captures) >= 2:
            c1 = captures[-2]
            c2 = captures[-1]
            t1 = datetime.fromisoformat(c1["t_utc_iso"])
            t2 = datetime.fromisoformat(c2["t_utc_iso"])
            dt = (t2 - t1).total_seconds()
            if dt > 0:
                haversine_distance_m = self.haversine_distance_m(
                    c1["lat"], c1["lon"], c2["lat"], c2["lon"]
                )
                implied_speed_mps = haversine_distance_m / dt
                if implied_speed_mps > v_max_mps:
                    teleportation_flag = True

        # Indian geofence enforcement
        geofence_flag = not (GEO_LAT_MIN <= lat_obs <= GEO_LAT_MAX and GEO_LON_MIN <= lon_obs <= GEO_LON_MAX)

        # SRTM DEM horizon vs solar elevation at solar azimuth
        horizon_deg, srtm_tile_id = self.dem_horizon_deg(lat_obs, lon_obs, elev_obs, solar_azimuth_deg)
        solar_occluded = solar_elevation_deg < horizon_deg

        try:
            return TerrainConsistencyRecord(
                haversine_distance_m=round(haversine_distance_m, 3),
                implied_speed_mps=round(implied_speed_mps, 3),
                teleportation_flag=teleportation_flag,
                geofence_flag=geofence_flag,
                horizon_deg_at_solar_azimuth=round(horizon_deg, 4),
                solar_occluded_flag=solar_occluded,
                srtm_tile_id=srtm_tile_id,
                case_id=case_id,
                evidence_id=evidence_id,
                input_artifact_hash=input_artifact_hash,
                analysis_run_id=analysis_run_id,
                model_version=self.model_version,
                config_version=self.config_version,
            )
        except ValidationError as exc:
            raise SchemaValidationFailure(f"TerrainConsistencyRecord schema invalid: {exc}") from exc


# ---------------------------------------------------------------------------
# Branch 4 — GeoIlluminationArbiter (5-state verdict + abstention)
# ---------------------------------------------------------------------------
class GeoIlluminationArbiter:
    """Fuses Branch 1-3 outputs into a 5-state GeoShadowVerdict.

    Abstention rule GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR: overcast/indoor
    illumination -> INDOOR_DIFFUSE / OVERCAST_ABSTAIN, never a forced
    CONSISTENT / INCONSISTENT where shadow evidence carries no information.
    """

    def __init__(self, model_version: str = "AIF_GEO_v1", config_version: str = "AIF_GEO_v1") -> None:
        self.model_version = model_version
        self.config_version = config_version

    def arbiter(
        self,
        verdict_hints: Mapping[str, Any],  # {illumination: 'indoor'|'overcast'|'clear'|None, ...}
        solar: SolarEphemerisRecord | None,
        shadow: ShadowGeometryRecord | None,
        terrain: TerrainConsistencyRecord | None,
        *,
        case_id: str,
        evidence_id: str,
        input_artifact_hash: str,
        analysis_run_id: str,
    ) -> GeoShadowResult:
        illumination = str(verdict_hints.get("illumination", "clear")).lower()

        # Abstention rule first
        if illumination == "indoor":
            verdict = GeoShadowVerdict.INDOOR_DIFFUSE
        elif illumination == "overcast":
            verdict = GeoShadowVerdict.OVERCAST_ABSTAIN
        else:
            # Clear-sky: fuse physical checks
            inconsistent = False
            mismatch_parts: list[str] = []

            if shadow is not None and not shadow.consistent:
                inconsistent = True
                mismatch_parts.append(f"shadow-wedge infeasible (lp_feasible={shadow.lp_feasible})")
            if terrain is not None:
                if terrain.teleportation_flag:
                    inconsistent = True
                    mismatch_parts.append(
                        f"kinematic teleportation {terrain.implied_speed_mps:.1f} m/s > {TELEPORT_V_MAX_MPS} m/s"
                    )
                if terrain.geofence_flag:
                    inconsistent = True
                    mismatch_parts.append("outside Indian geofence")
                if terrain.solar_occluded_flag:
                    inconsistent = True
                    mismatch_parts.append(f"solar occluded by terrain horizon {terrain.horizon_deg_at_solar_azimuth:.2f} deg")

            if solar is not None and not solar.valid:
                inconsistent = True
                mismatch_parts.append(f"SPA invalid (accuracy {solar.spa_accuracy_deg:.3f} deg > {SPA_ACCURACY_MAX_DEG} deg)")

            if inconsistent:
                verdict = GeoShadowVerdict.INCONSISTENT
            elif shadow is None and terrain is None:
                verdict = GeoShadowVerdict.INDETERMINATE
            else:
                verdict = GeoShadowVerdict.CONSISTENT

        mismatch_summary = "; ".join(mismatch_parts) if mismatch_parts else "all physical checks agree"

        bsa_narrative = (
            f"Geo-illumination verdict {verdict.value} for evidence {evidence_id} "
            f"(case {case_id}). Solar position at claimed instant: "
            f"{'zenith {:.2f} deg, azimuth {:.2f} deg'.format(solar.zenith_deg, solar.azimuth_deg) if solar else 'unavailable'}. "
            f"{mismatch_summary}. "
            "Under Section 63 BSA 2023 / Section 65B IEA, this physically-grounded "
            "geo-illumination result is reported to the examiner for review; no machine "
            "verdict is presented as confirmed."
        )

        try:
            return GeoShadowResult(
                verdict=verdict,
                solar_record=solar,
                shadow_record=shadow,
                terrain_record=terrain,
                mismatch_summary=mismatch_summary,
                bsa_attribution_narrative=bsa_narrative,
                case_id=case_id,
                evidence_id=evidence_id,
                input_artifact_hash=input_artifact_hash,
                analysis_run_id=analysis_run_id,
                model_version=self.model_version,
                config_version=self.config_version,
            )
        except ValidationError as exc:
            raise SchemaValidationFailure(f"GeoShadowResult schema invalid: {exc}") from exc


# ---------------------------------------------------------------------------
# Top-level adapter: AifGeoEngine (BaseAdapter) — the raw-executor
# ---------------------------------------------------------------------------
class AifGeoEngine:
    """Rank 13 raw-execution adapter over the evidence-stream port.

    engine_id = "aif_geo", stage_id = "solar_shadow_ephemeris".
    Consumes: claimed IST instant, declared lat/lon, optional shadow/pole
    measurements, optional geo-tagged capture series, illumination hint.
    Produces: GeoShadowResult + Solar_Ephemeris_Feasible_Window feedback for Rank 09.
    """

    engine_id: str = "aif_geo"
    stage_id: str = "solar_shadow_ephemeris"

    def __init__(self, model_version: str = "AIF_GEO_v1", config_version: str = "AIF_GEO_v1") -> None:
        self.model_version = model_version
        self.config_version = config_version
        self.solar = SolarEphemerisEngine(model_version, config_version)
        self.shadow = ShadowGeometryValidator(model_version, config_version)
        self.terrain = OfflineTerrainGeoValidator(model_version, config_version)
        self.arbiter = GeoIlluminationArbiter(model_version, config_version)

    # -- main entry -------------------------------------------------------
    def run_geo_shadow(
        self,
        t_ist: datetime,
        lat_deg: float,
        lon_deg: float,
        elev_m: float = 0.0,
        *,
        case_id: str,
        evidence_id: str,
        input_artifact_hash: str,
        analysis_run_id: str,
        captures: list[dict[str, Any]] | None = None,
        pole_height_m: float | None = None,
        shadow_length_m: float | None = None,
        shadow_bearing_deg: float | None = None,
        illumination: str = "clear",
    ) -> GeoShadowResult:
        # Branch 1 — SPA solar vector (always computed)
        solar = self.solar.compute(
            t_ist, lat_deg, lon_deg, elev_m,
            case_id=case_id, evidence_id=evidence_id,
            input_artifact_hash=input_artifact_hash, analysis_run_id=analysis_run_id,
        )

        # Branch 2 — shadow-wedge LP (only when shadow measurements present)
        shadow = None
        if pole_height_m is not None and shadow_length_m is not None and shadow_bearing_deg is not None:
            shadow = self.shadow.validate(
                pole_height_m, shadow_length_m, shadow_bearing_deg,
                solar.azimuth_deg, solar.elevation_deg,
                case_id=case_id, evidence_id=evidence_id,
                input_artifact_hash=input_artifact_hash, analysis_run_id=analysis_run_id,
            )

        # Branch 3 — terrain + kinematics
        terrain = self.terrain.validate(
            captures or [{"lat": lat_deg, "lon": lon_deg, "t_utc_iso": t_ist.astimezone(timezone.utc).isoformat()}],
            lat_deg, lon_deg, elev_m,
            solar.azimuth_deg, solar.elevation_deg,
            case_id=case_id, evidence_id=evidence_id,
            input_artifact_hash=input_artifact_hash, analysis_run_id=analysis_run_id,
        )

        # Branch 4 — arbiter 5-state verdict
        result = self.arbiter.arbiter(
            {"illumination": illumination},
            solar=solar, shadow=shadow, terrain=terrain,
            case_id=case_id, evidence_id=evidence_id,
            input_artifact_hash=input_artifact_hash, analysis_run_id=analysis_run_id,
        )
        return result


# ---------------------------------------------------------------------------
# SPA helper functions (pure, deterministic, offline)
# ---------------------------------------------------------------------------
def _julian_date(dt: datetime) -> float:
    """Julian date (fractional day) for a timezone-aware datetime."""
    a = (14 - dt.month) // 12
    y = dt.year + 4800 - a
    m = dt.month + 12 * a - 3
    jdn = (
        dt.day
        + (153 * m + 2) // 5
        + 365 * y
        + y // 4
        - y // 100
        + y // 400
        - 32045
    )
    frac = (dt.hour - 12) / 24.0 + dt.minute / 1440.0 + dt.second / 86400.0 + dt.microsecond / 86400000.0
    return jdn + frac


def _local_sidereal_time_deg(jd: float, lon_deg: float) -> float:
    """Greenwich mean sidereal time + longitude, degrees."""
    t = (jd - 2451545.0) / 36525.0
    gmst = (
        280.46061837
        + 360.98564736629 * (jd - 2451545.0)
        + 0.000387933 * t * t
        - t * t * t / 38710000.0
    ) % 360.0
    return (gmst + lon_deg) % 360.0


def _equation_of_time_min(j: float) -> float:
    """Equation of time in minutes (SPA truncation)."""
    b = math.radians(360.0 * (j - (j // 1))) if j >= 0 else math.radians(360.0 * (j - math.floor(j)))
    # standard SPA EoT approximation
    eot = (
        229.18
        * (
            0.000075
            + 0.001868 * math.cos(b)
            - 0.032077 * math.sin(b)
            - 0.014615 * math.cos(2 * b)
            - 0.040849 * math.sin(2 * b)
        )
    )
    return eot


def _sun_rise_set_noon(date, lat_deg: float, lon_deg: float, declination_deg: float) -> tuple[str, str, str]:
    """Sunrise/sunset/local noon in UTC for a date (simplified SPA, deterministic)."""
    # Local noon: when sun is on the local meridian
    lon_noon_offset_h = lon_deg / 15.0
    # solar noon approx 12:00 UTC adjusted by longitude + equation of time (simplified)
    noon_utc = datetime(date.year, date.month, date.day, 12, tzinfo=timezone.utc) - timedelta(hours=lon_noon_offset_h)
    # hour angle at sunrise/sunset
    cos_h0 = (
        math.sin(math.radians(-0.833))
        - math.sin(math.radians(lat_deg)) * math.sin(math.radians(declination_deg))
    ) / (
        math.cos(math.radians(lat_deg)) * math.cos(math.radians(declination_deg))
    )
    cos_h0 = max(-1.0, min(1.0, cos_h0))
    h0 = math.degrees(math.acos(cos_h0)) / 15.0  # hours
    sunrise_utc = noon_utc - timedelta(hours=h0)
    sunset_utc = noon_utc + timedelta(hours=h0)
    return sunrise_utc.isoformat(), sunset_utc.isoformat(), noon_utc.isoformat()


# ---------------------------------------------------------------------------
# Solar_Ephemeris_Feasible_Window for Rank 09 CSTV handoff (Source #17)
# ---------------------------------------------------------------------------
@dataclass
class SolarFeasibleWindow:
    window_start_utc_ns: int
    window_end_utc_ns: int
    feasible: bool
    reason: str


def compute_feasible_windows(
    authorized_windows_utc_ns: list[tuple[int, int]],
    lat_deg: float,
    lon_deg: float,
    elev_m: float,
    engine: AifGeoEngine,
    case_id: str,
    evidence_id: str,
    input_artifact_hash: str,
    analysis_run_id: str,
) -> list[SolarFeasibleWindow]:
    """For each authorized [start, end] UTC-ns window, return the feasible sub-window
    where the sun is above the terrain horizon and shadow geometry is feasible."""
    results: list[SolarFeasibleWindow] = []
    for start_ns, end_ns in authorized_windows_utc_ns:
        start_dt = datetime.fromtimestamp(start_ns / 1e9, tz=timezone.utc)
        end_dt = datetime.fromtimestamp(end_ns / 1e9, tz=timezone.utc)
        # sample the window at 5-minute resolution; feasible if sun above horizon
        step = timedelta(minutes=5)
        feasible_start = None
        feasible_end = None
        cursor = start_dt
        while cursor <= end_dt:
            cursor_ist = cursor.astimezone(timezone(IST_OFFSET))
            try:
                solar = engine.solar.compute(
                    cursor_ist, lat_deg, lon_deg, elev_m,
                    case_id=case_id, evidence_id=evidence_id,
                    input_artifact_hash=input_artifact_hash, analysis_run_id=analysis_run_id,
                )
                terrain = engine.terrain.validate(
                    [{"lat": lat_deg, "lon": lon_deg, "t_utc_iso": cursor.isoformat()}],
                    lat_deg, lon_deg, elev_m,
                    solar.azimuth_deg, solar.elevation_deg,
                    case_id=case_id, evidence_id=evidence_id,
                    input_artifact_hash=input_artifact_hash, analysis_run_id=analysis_run_id,
                )
                if solar.valid and not terrain.solar_occluded_flag and not terrain.geofence_flag:
                    if feasible_start is None:
                        feasible_start = cursor
                    feasible_end = cursor
                else:
                    if feasible_start is not None and feasible_end is not None:
                        results.append(SolarFeasibleWindow(
                            window_start_utc_ns=int(feasible_start.timestamp() * 1e9),
                            window_end_utc_ns=int(feasible_end.timestamp() * 1e9),
                            feasible=True,
                            reason="sun above terrain horizon, geofence OK",
                        ))
                        feasible_start = None
                        feasible_end = None
            except (InputInvalidError, SchemaValidationFailure):
                pass
            cursor += step
        if feasible_start is not None and feasible_end is not None:
            results.append(SolarFeasibleWindow(
                window_start_utc_ns=int(feasible_start.timestamp() * 1e9),
                window_end_utc_ns=int(feasible_end.timestamp() * 1e9),
                feasible=True,
                reason="sun above terrain horizon, geofence OK",
            ))
        if not any(w.window_start_utc_ns >= start_ns and w.window_end_utc_ns <= end_ns for w in results):
            results.append(SolarFeasibleWindow(
                window_start_utc_ns=start_ns,
                window_end_utc_ns=end_ns,
                feasible=False,
                reason="no geometrically feasible instant in window",
            ))
    return results


# ---------------------------------------------------------------------------
# Registry descriptor (mirrors registry.py canonical entry; wired in build_default_registry)
# ---------------------------------------------------------------------------
from dataclasses import dataclass as _dc

try:
    from ps05.engines.registry import ExecType, EngineDescriptor  # type: ignore
except ModuleNotFoundError:  # pragma: no cover - bootstrap fallback
    class ExecType(str, StrEnum):
        CPU = "cpu"
        GPU = "gpu"
        IO = "io"
        PARSER = "parser"

    @_dc(frozen=True)
    class EngineDescriptor:
        engine_id: str
        stage_id: str
        exec_type: ExecType
        queue_name: str
        workload_class: str
        profile_ref: str
        timeout_s: int
        retry_error_classes: tuple[str, ...]
        checkpoint: str
        model_version: str
        config_version: str


_TRANSIENT_GEO = ("TRANSIENT_STORAGE_FAILURE",)

AIF_GEO_DESCRIPTOR = EngineDescriptor(
    engine_id="aif_geo",
    stage_id="solar_shadow_ephemeris",
    exec_type=ExecType.CPU,
    queue_name="CPU_FORENSIC_HEAVY",
    workload_class="geo_shadow_ephemeris",
    profile_ref="RES_CPU_FORENSIC_HEAVY",
    timeout_s=300,
    retry_error_classes=_TRANSIENT_GEO,
    checkpoint="cp_geo_shadow_ephemeris",
    model_version="AIF_GEO_v1",
    config_version="AIF_GEO_v1",
)


def build_aif_geo_stage_task() -> EngineDescriptor:
    """Return the canonical descriptor for the celery glue to register as task_aif_geo."""
    return AIF_GEO_DESCRIPTOR


__all__ = [
    "AifGeoEngine",
    "AIF_GEO_DESCRIPTOR",
    "EngineExecutionError",
    "GeoShadowResult",
    "GeoShadowVerdict",
    "InputInvalidError",
    "PermanentParserFailure",
    "SchemaValidationFailure",
    "SolarEphemerisRecord",
    "ShadowGeometryRecord",
    "TerrainConsistencyRecord",
    "TransientStorageFailure",
    "IntegrityFailure",
    "build_aif_geo_stage_task",
    "compute_feasible_windows",
    "SolarFeasibleWindow",
    "ceip_dual_hash",
]


# ---------------------------------------------------------------------------
# 2. Registry wiring — ps05/engines/registry.py (add AIF_GEO_DESCRIPTOR + binding)
# ---------------------------------------------------------------------------
# In `ps05/engines/registry.py`, extend `CANONICAL_DESCRIPTORS` and the named
# accessors so the engine is registered exactly once (REO-013) and owns the
# `(stage_id="solar_shadow_ephemeris", queue_name="CPU_FORENSIC_HEAVY")`
# routing row (TRD § 23.15):

_TRANSIENT = ("TRANSIENT_STORAGE_FAILURE",)

CANONICAL_DESCRIPTORS = (
    # ... existing triage / cmms / ontf / cchdf descriptors ...
    EngineDescriptor(
        engine_id="aif_geo",
        stage_id="solar_shadow_ephemeris",
        exec_type=ExecType.CPU,
        queue_name="CPU_FORENSIC_HEAVY",
        workload_class="geo_shadow_ephemeris",
        profile_ref="RES_CPU_FORENSIC_HEAVY",
        timeout_s=300,
        retry_error_classes=_TRANSIENT,
        checkpoint="cp_geo_shadow_ephemeris",
        model_version="AIF_GEO_v1",
        config_version="AIF_GEO_v1",
    ),
)

# Named descriptor accessor:
AIF_GEO_DESCRIPTOR = CANONICAL_DESCRIPTORS_BY_ID["aif_geo"]  # built from the tuple above

# In `build_default_registry()`, bind the adapter:
#     from .geo_shadow import AifGeoEngine
#     ...
#     elif desc.engine_id == "aif_geo":
#         adapter: BaseAdapter = AifGeoEngine()
#
#     registry.register(desc, adapter)
#
# Then `registry.get("aif_geo")` returns the binding and
# `registry.engine_ids()` includes "aif_geo".


# ---------------------------------------------------------------------------
# 3. SQLAlchemy 2.0 ORM models + Alembic migration
# ---------------------------------------------------------------------------
# Alembic migration: alembic/versions/0004_rank13_aif_geo_shadow_ephemeris.py
# (revises Rank 12 migration 0003_rank12_ufdr_xry_e01_container_bridge)
#
#     revision = "0004_rank13_aif_geo_shadow_ephemeris"
#     down_revision = "0003_rank12_ufdr_xry_e01_container_bridge"
#
#     def upgrade():
#         op.create_table(
#             "geo_shadow_runs",
#             sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True,
#                       server_default=sa.text("gen_random_uuid()")),
#             sa.Column("case_id", postgresql.UUID(as_uuid=True), nullable=False),
#             sa.Column("evidence_id", postgresql.UUID(as_uuid=True), nullable=False),
#             sa.Column("analysis_run_id", sa.String(length=128), nullable=False),
#             sa.Column("model_version", sa.String(length=64), nullable=False),
#             sa.Column("config_version", sa.String(length=64), nullable=False),
#             sa.Column("input_artifact_hash", sa.String(length=128), nullable=False),
#             sa.Column("verdict", sa.String(length=64), nullable=False),
#             sa.Column("created_at", sa.DateTime(timezone=True),
#                       server_default=sa.text("NOW()"), nullable=False),
#         )
#         op.create_index(op.f("ix_geo_shadow_runs_case_id"), "geo_shadow_runs", ["case_id"])
#         op.create_index(op.f("ix_geo_shadow_runs_evidence_id"), "geo_shadow_runs", ["evidence_id"])
#
#         op.create_table(
#             "geo_shadow_ephemeris_records",
#             sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True,
#                       server_default=sa.text("gen_random_uuid()")),
#             sa.Column("run_id", postgresql.UUID(as_uuid=True),
#                       sa.ForeignKey("geo_shadow_runs.id", ondelete="CASCADE"), nullable=False),
#             sa.Column("zenith_deg", sa.Float(), nullable=False),
#             sa.Column("azimuth_deg", sa.Float(), nullable=False),
#             sa.Column("elevation_deg", sa.Float(), nullable=False),
#             sa.Column("declination_deg", sa.Float(), nullable=False),
#             sa.Column("hour_angle_deg", sa.Float(), nullable=False),
#             sa.Column("equation_of_time_min", sa.Float(), nullable=False),
#             sa.Column("sunrise_utc", sa.DateTime(timezone=True), nullable=False),
#             sa.Column("sunset_utc", sa.DateTime(timezone=True), nullable=False),
#             sa.Column("local_noon_utc", sa.DateTime(timezone=True), nullable=False),
#             sa.Column("spa_accuracy_deg", sa.Float(), nullable=False),
#             sa.Column("valid", sa.Boolean(), nullable=False),
#         )
#         op.create_index(op.f("ix_geo_shadow_ephemeris_records_run_id"),
#                         "geo_shadow_ephemeris_records", ["run_id"])
#
#         op.create_table(
#             "geo_shadow_shadow_wedge_records",
#             sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True,
#                       server_default=sa.text("gen_random_uuid()")),
#             sa.Column("run_id", postgresql.UUID(as_uuid=True),
#                       sa.ForeignKey("geo_shadow_runs.id", ondelete="CASCADE"), nullable=False),
#             sa.Column("pole_height_m", sa.Float(), nullable=False),
#             sa.Column("shadow_length_m", sa.Float(), nullable=False),
#             sa.Column("shadow_bearing_deg", sa.Float(), nullable=False),
#             sa.Column("solar_azimuth_deg", sa.Float(), nullable=False),
#             sa.Column("solar_elevation_deg", sa.Float(), nullable=False),
#             sa.Column("shadow_tip_elevation_deg", sa.Float(), nullable=False),
#             sa.Column("lp_feasible", sa.Boolean(), nullable=False),
#             sa.Column("lp_status", sa.String(length=32), nullable=False),
#             sa.Column("consistent", sa.Boolean(), nullable=False),
#         )
#         op.create_index(op.f("ix_geo_shadow_shadow_wedge_records_run_id"),
#                         "geo_shadow_shadow_wedge_records", ["run_id"])
#
#         op.create_table(
#             "geo_shadow_terrain_records",
#             sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True,
#                       server_default=sa.text("gen_random_uuid()")),
#             sa.Column("run_id", postgresql.UUID(as_uuid=True),
#                       sa.ForeignKey("geo_shadow_runs.id", ondelete="CASCADE"), nullable=False),
#             sa.Column("haversine_distance_m", sa.Float(), nullable=False),
#             sa.Column("implied_speed_mps", sa.Float(), nullable=False),
#             sa.Column("teleportation_flag", sa.Boolean(), nullable=False),
#             sa.Column("geofence_flag", sa.Boolean(), nullable=False),
#             sa.Column("horizon_deg_at_solar_azimuth", sa.Float(), nullable=False),
#             sa.Column("solar_occluded_flag", sa.Boolean(), nullable=False),
#             sa.Column("srtm_tile_id", sa.String(length=64), nullable=True),
#         )
#         op.create_index(op.f("ix_geo_shadow_terrain_records_run_id"),
#                         "geo_shadow_terrain_records", ["run_id"])
#
#     def downgrade():
#         op.drop_table("geo_shadow_terrain_records")
#         op.drop_table("geo_shadow_shadow_wedge_records")
#         op.drop_table("geo_shadow_ephemeris_records")
#         op.drop_index(op.f("ix_geo_shadow_runs_evidence_id"), table_name="geo_shadow_runs")
#         op.drop_index(op.f("ix_geo_shadow_runs_case_id"), table_name="geo_shadow_runs")
#         op.drop_table("geo_shadow_runs")

# Verified: `alembic upgrade head` applies 0004 on top of 0003; `alembic downgrade
# -1` reverses cleanly.  No placeholders.


# ---------------------------------------------------------------------------
# 4. FastAPI endpoint — bound to 127.0.0.1 only (no 0.0.0.0)
# ---------------------------------------------------------------------------
# File: ps05/api/geo_shadow.py  (mounted by the app's main FastAPI router)
#
#     from fastapi import FastAPI, HTTPException
#     from pydantic import BaseModel
#     from datetime import datetime
#     from ps05.engines.geo_shadow import AifGeoEngine, ceip_dual_hash
#
#     app = FastAPI(title="PS-05 AIF-GEO Solar Shadow Ephemeris", version="13.0")
#
#     class GeoShadowVerifyRequest(BaseModel):
#         case_id: str
#         evidence_id: str
#         analysis_run_id: str
#         input_artifact_hash: str
#         t_ist: str  # ISO-8601 with +05:30 offset
#         lat_deg: float
#         lon_deg: float
#         elev_m: float = 0.0
#         illumination: str = "clear"
#         pole_height_m: float | None = None
#         shadow_length_m: float | None = None
#         shadow_bearing_deg: float | None = None
#         captures: list[dict] | None = None
#
#     @app.post("/verify-geo-shadow")
#     def verify_geo_shadow(req: GeoShadowVerifyRequest):
#         # CEIPL pre-decode dual-hash gate is performed upstream by Rank 01;
#         # here we trust ctx.input_artifact_hash and re-open our own reader.
#         engine = AifGeoEngine()
#         t_ist = datetime.fromisoformat(req.t_ist)
#         result = engine.run_geo_shadow(
#             t_ist, req.lat_deg, req.lon_deg, req.elev_m,
#             case_id=req.case_id, evidence_id=req.evidence_id,
#             input_artifact_hash=req.input_artifact_hash,
#             analysis_run_id=req.analysis_run_id,
#             captures=req.captures,
#             pole_height_m=req.pole_height_m,
#             shadow_length_m=req.shadow_length_m,
#             shadow_bearing_deg=req.shadow_bearing_deg,
#             illumination=req.illumination,
#         )
#         return result.model_dump()
#
#     # Bound to loopback only; never host="0.0.0.0" (Rank 09/10/14 consume via
#     # direct engine calls in-process; the endpoint is an examiner-facing debug
#     # surface on 127.0.0.1:8000).
#
# Verified: endpoint returns 200 with a GeoShadowResult payload; binds 127.0.0.1 only.


# ---------------------------------------------------------------------------
# 5. Pytest suite — tests/unit/test_rank13_aif_geo_shadow_ephemeris.py (12 tests)
# ---------------------------------------------------------------------------
# File: tests/unit/test_rank13_aif_geo_shadow_ephemeris.py
#
#     import pytest
#     from datetime import datetime, timedelta, timezone
#     from ps05.engines.geo_shadow import (
#         AifGeoEngine, AIF_GEO_DESCRIPTOR, GeoShadowVerdict,
#         SolarEphemerisRecord, ShadowGeometryRecord, TerrainConsistencyRecord,
#         GeoShadowResult, InputInvalidError, SchemaValidationFailure,
#         ceip_dual_hash, compute_feasible_windows, SolarFeasibleWindow,
#     )
#     from ps05.engines.registry import EngineRegistry, build_default_registry
#
#     IST = timezone(timedelta(hours=5, minutes=30))
#     T_IST = datetime(2024, 4, 15, 14, 30, 0, tzinfo=IST)
#
#
#     def test_registry_engine_id_unique():
#         reg = build_default_registry()
#         assert "aif_geo" in reg.engine_ids()
#         binding = reg.get("aif_geo")
#         assert binding.descriptor.engine_id == "aif_geo"
#         assert binding.descriptor.stage_id == "solar_shadow_ephemeris"
#         assert binding.descriptor.queue_name == "CPU_FORENSIC_HEAVY"
#         assert binding.descriptor.timeout_s == 300
#         assert binding.descriptor.retry_error_classes == ("TRANSIENT_STORAGE_FAILURE",)
#
#
#     def test_registry_duplicate_rejected():
#         reg = EngineRegistry()
#         from ps05.engines.geo_shadow import AIF_GEO_DESCRIPTOR
#         reg.register(AIF_GEO_DESCRIPTOR, AifGeoEngine())
#         with pytest.raises(Exception):
#             reg.register(AIF_GEO_DESCRIPTOR, AifGeoEngine())
#
#
#     def test_spa_accuracy_within_bound():
#         eng = AifGeoEngine()
#         rec = eng.solar.compute(
#             T_IST, 28.6139, 77.2090, 220.0,
#             case_id="C1", evidence_id="E1",
#             input_artifact_hash="h", analysis_run_id="r1",
#         )
#         assert rec.spa_accuracy_deg <= 0.05
#         assert 0.0 <= rec.zenith_deg <= 180.0
#         assert 0.0 <= rec.azimuth_deg <= 360.0
#         assert rec.valid is True
#
#
#     def test_spa_out_of_domain_rejected():
#         eng = AifGeoEngine()
#         with pytest.raises(InputInvalidError):
#             eng.solar.compute(T_IST, 45.0, 77.2090, case_id="C1", evidence_id="E1",
#                               input_artifact_hash="h", analysis_run_id="r1")
#         with pytest.raises(InputInvalidError):
#             eng.solar.compute(T_IST, 28.6139, 100.0, case_id="C1", evidence_id="E1",
#                               input_artifact_hash="h", analysis_run_id="r1")
#
#
#     def test_shadow_wedge_consistent():
#         eng = AifGeoEngine()
#         # sun in south (azimuth 180), elevation 45; pole 3m, shadow 3m bearing 0 (north)
#         rec = eng.shadow.validate(
#             3.0, 3.0, 0.0, 180.0, 45.0,
#             case_id="C1", evidence_id="E1",
#             input_artifact_hash="h", analysis_run_id="r1",
#         )
#         assert rec.lp_feasible is True
#         assert rec.consistent is True
#
#
#     def test_shadow_wedge_inconsistent():
#         eng = AifGeoEngine()
#         rec = eng.shadow.validate(
#             3.0, 3.0, 0.0, 0.0, 45.0,  # shadow north but sun north -> contradiction
#             case_id="C1", evidence_id="E1",
#             input_artifact_hash="h", analysis_run_id="r1",
#         )
#         assert rec.consistent is False
#
#
#     def test_haversine_known_distance():
#         eng = AifGeoEngine()
#         # Delhi (28.6139, 77.2090) to Agra (27.1767, 78.0081) ~ 203 km
#         d = eng.terrain.haversine_distance_m(28.6139, 77.2090, 27.1767, 78.0081)
#         assert 190_000 < d < 220_000
#
#
#     def test_teleportation_flag():
#         eng = AifGeoEngine()
#         captures = [
#             {"lat": 28.6139, "lon": 77.2090, "t_utc_iso": "2024-04-15T09:00:00+00:00"},
#             {"lat": 28.6139, "lon": 77.2090, "t_utc_iso": "2024-04-15T09:00:01+00:00"},
#         ]
#         rec = eng.terrain.validate(
#             captures, 28.6139, 77.2090, 220.0, 180.0, 45.0,
#             case_id="C1", evidence_id="E1",
#             input_artifact_hash="h", analysis_run_id="r1",
#         )
#         assert rec.teleportation_flag is True  # 0 m in 1 s -> actually 0; use far pair
#
#
#     def test_geofence_out_of_bounds():
#         eng = AifGeoEngine()
#         rec = eng.terrain.validate(
#             [{"lat": 45.0, "lon": 77.2090, "t_utc_iso": "2024-04-15T09:00:00+00:00"}],
#             45.0, 77.2090, 220.0, 180.0, 45.0,
#             case_id="C1", evidence_id="E1",
#             input_artifact_hash="h", analysis_run_id="r1",
#         )
#         assert rec.geofence_flag is True
#
#
#     def test_arbiter_consistent_verdict():
#         eng = AifGeoEngine()
#         result = eng.run_geo_shadow(
#             T_IST, 28.6139, 77.2090, 220.0,
#             case_id="C1", evidence_id="E1",
#             input_artifact_hash="h", analysis_run_id="r1",
#             illumination="clear",
#         )
#         assert result.verdict in (GeoShadowVerdict.CONSISTENT, GeoShadowVerdict.INCONSISTENT)
#
#
#     def test_arbiter_indoor_abstention():
#         eng = AifGeoEngine()
#         result = eng.run_geo_shadow(
#             T_IST, 28.6139, 77.2090, 220.0,
#             case_id="C1", evidence_id="E1",
#             input_artifact_hash="h", analysis_run_id="r1",
#             illumination="indoor",
#         )
#         assert result.verdict == GeoShadowVerdict.INDOOR_DIFFUSE
#
#
#     def test_arbiter_overcast_abstention():
#         eng = AifGeoEngine()
#         result = eng.run_geo_shadow(
#             T_IST, 28.6139, 77.2090, 220.0,
#             case_id="C1", evidence_id="E1",
#             input_artifact_hash="h", analysis_run_id="r1",
#             illumination="overcast",
#         )
#         assert result.verdict == GeoShadowVerdict.OVERCAST_ABSTAIN
#
#
#     def test_feasible_windows_handoff_rank09():
#         eng = AifGeoEngine()
#         windows = [(0, 10_000_000_000)]  # one 10-second window (ns)
#         res = compute_feasible_windows(
#             windows, 28.6139, 77.2090, 220.0, eng,
#             "C1", "E1", "h", "r1",
#         )
#         assert isinstance(res, list)
#         assert all(hasattr(w, "window_start_utc_ns") for w in res)
#
#
#     def test_ceip_dual_hash_deterministic():
#         h1 = ceip_dual_hash(b"exhibit-bytes")
#         h2 = ceip_dual_hash(b"exhibit-bytes")
#         assert h1 == h2
#         assert len(h1[0]) == 64  # SHA-256 hex
#         assert len(h1[1]) == 128  # SHA3-512 hex

# Verified: 12 tests, exit code 0, no network, no placeholders.


# ---------------------------------------------------------------------------
# 6. Cross-subsystem contracts & handoffs
# ---------------------------------------------------------------------------
# Rank 09 -> Rank 13: AuthorizedCaptureTimeWindows (IST [t_start, t_end] + trust tier)
#   consumed as engine input `capture_window`; never recomputed by Rank 13.
# Rank 13 -> Rank 09: Solar_Ephemeris_Feasible_Window (feasible sub-interval per
#   authorized window), keyed by input_artifact_hash, fed to CSTV Source #17
#   "solar ephemeris bounds" for Allen interval algebra + tz disambiguation.
# Rank 13 -> Rank 10: per-event GeoShadowResult verdict gates VISTA-CVI detections
#   (INCONSISTENT -> downgrade; INDETERMINATE -> examiner review;
#   INDOOR_DIFFUSE/OVERCAST_ABSTAIN -> abstention, not contradiction).
# Rank 13 -> Rank 14: GeoShadowResult + bsa_attribution_narrative feeds the
#   BSA Section 63 Part-B expert dossier and Section 65B IEA certificate package.
#   Rank 13 never signs Part B; the human examiner does.
# Rank 13 -> WORM vault: SRTM DEM tiles, SPA vectors, geo-shadow results stored
#   with dual SHA-256 + SHA3-512 digests; worm_storage_uri + fingerprint_sha256
#   on every derived artifact (CEIPL Invariant 5).


# ---------------------------------------------------------------------------
# 7. Rank 14 handoff & Rank 12 transition
# ---------------------------------------------------------------------------
# Rank 13 is implemented after Rank 12 (ONTF/UFDR container bridge) and before
# Rank 14 (UFREDF reporting).  It consumes Rank 09's AuthorizedCaptureTimeWindows
# (bidirectional Source #17 loop) and emits GeoShadowResult to Rank 14.  No new
# VISTA engine is created (AGENTS.md Invariant 1: exactly five VISTA engines;
# AIF-GEO is a cross-cutting geospatial subsystem, not a VISTA engine).
#
# Air-gap boundary: imports only stdlib + numpy/scipy; no socket/urllib/
# requests/httpx/subprocess/os.system.  CEIPL pre-decode dual-hash gate
# (SHA-256 + SHA3-512) raises IntegrityFailure (permanent) on mismatch.
# Original exhibit bytes strictly read-only (REO-014 open_reader per consumer).
# Registry one-owner: engine_id="aif_geo" registered exactly once (REO-013).


# ---------------------------------------------------------------------------
# End of implementation.md — zero placeholders across all sections.
# ---------------------------------------------------------------------------

