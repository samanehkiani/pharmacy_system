import pytest
from datetime import date
from models import (
    Medication, MedicationBatch, DrugSchedule,
    InsurancePolicy, PrescriptionOrder, PrescriptionItem
)

@pytest.fixture
def amoxicillin_antibiotic():
    med = Medication(
        sku="MED-AMOX-500",
        brand_name="Amoxil",
        generic_name="Amoxicillin",
        schedule=DrugSchedule.PRESCRIPTION_ONLY,
        unit_price=20.0
    )
    med.batches = [
        MedicationBatch(batch_number="B101", expiration_date=date(2026, 12, 31), quantity_in_stock=50)
    ]
    return med

@pytest.fixture
def morphine_controlled():
    med = Medication(
        sku="MED-MORPH-10",
        brand_name="Morphine Sulfate",
        generic_name="Morphine",
        schedule=DrugSchedule.CONTROLLED_NARCOTIC,
        unit_price=45.0
    )
    med.batches = [
        MedicationBatch(batch_number="B990", expiration_date=date(2027, 6, 30), quantity_in_stock=10)
    ]
    return med

@pytest.fixture
def gold_insurance():
    return InsurancePolicy(provider_name="MedicarePlus", coverage_ratio=0.80, max_claim_limit=300.0)
