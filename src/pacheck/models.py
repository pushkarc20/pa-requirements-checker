"""Internal models: the only patient data the engine can ever see.

Privacy by schema: each model lists exactly the fields the policy needs. Models are
frozen and reject unknown fields, so nothing else can be attached later. There are
no fields for names, addresses, telecom, identifiers, narrative, notes or display
text (docs/SPEC.md section 4.1).
"""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)


class Coding(_Strict):
    system: str | None = None
    code: str | None = None


class PatientInfo(_Strict):
    id: str
    birth_date: str | None = None


class CoverageInfo(_Strict):
    id: str
    status: str | None = None
    payor_identifiers: tuple[Coding, ...] = ()  # identifier system and value, as a Coding
    period_start: str | None = None
    period_end: str | None = None


class ConditionInfo(_Strict):
    id: str
    codings: tuple[Coding, ...] = ()
    clinical_status: str | None = None
    verification_status: str | None = None


class ObservationInfo(_Strict):
    id: str
    status: str | None = None
    codings: tuple[Coding, ...] = ()
    effective_date_time: str | None = None
    has_effective_period: bool = False
    value: Decimal | None = None
    value_comparator: str | None = None
    unit: Coding | None = None  # UCUM system and code; the free-text unit is never read


class EncounterInfo(_Strict):
    id: str
    status: str | None = None
    encounter_class: Coding | None = None
    period_start: str | None = None


class ParsedRecord(_Strict):
    patient: PatientInfo | None = None
    coverages: tuple[CoverageInfo, ...] = ()
    conditions: tuple[ConditionInfo, ...] = ()
    observations: tuple[ObservationInfo, ...] = ()
    encounters: tuple[EncounterInfo, ...] = ()
