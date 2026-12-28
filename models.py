from dataclasses import dataclass, field
from enum import Enum
from datetime import date, datetime
from typing import List, Optional
import uuid

class DrugSchedule(Enum):
    OVER_THE_COUNTER = "otc"
    PRESCRIPTION_ONLY = "rx_only"
    CONTROLLED_NARCOTIC = "controlled"
    VACCINE = "vaccine"
    

class OrderStatus(Enum):
    PENDING = "pending"
    DISPENSED = "dispensed"
    CANCELLED = "cancelled"

@dataclass
class MedicationBatch:
    batch_number: str
    expiration_date: date
    quantity_in_stock: int

@dataclass
class Medication:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    sku: str = ""
    brand_name: str = ""
    generic_name: str = ""
    schedule: DrugSchedule = DrugSchedule.OVER_THE_COUNTER
    unit_price: float = 10.0
    requires_refrigeration: bool = False
    batches: List[MedicationBatch] = field(default_factory=list)

    @property
    def total_stock(self) -> int:
        return sum(b.quantity_in_stock for b in self.batches)

@dataclass
class InsurancePolicy:
    provider_name: str = "NationalHealth"
    policy_number: str = "POL-001"
    coverage_ratio: float = 0.70  # Covers 70% of total prescription cost
    max_claim_limit: float = 500.0

@dataclass
class PrescriptionItem:
    medication_id: str
    prescribed_quantity: int
    dosage_instructions: str

@dataclass
class PrescriptionOrder:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    patient_ssn: str = ""
    doctor_registration: str = ""
    items: List[PrescriptionItem] = field(default_factory=list)
    insurance: Optional[InsurancePolicy] = None
    status: OrderStatus = OrderStatus.PENDING
    final_patient_copay: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
