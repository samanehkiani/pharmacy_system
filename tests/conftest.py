from services import InventoryDispensingManager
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
@pytest.fixture
def pharmacy_shelves(amoxicillin_antibiotic, morphine_controlled):
    manager = InventoryDispensingManager()
    manager.register_medication(amoxicillin_antibiotic)
    manager.register_medication(morphine_controlled)

    snapshot = [
        (med, list(med.batches), [b.quantity_in_stock for b in med.batches])
        for med in manager.inventory.values()
    ]

    yield manager

    # teardown: restore batches and stock
    for med, batches, quantities in snapshot:
        med.batches = batches
        for batch, quantity in zip(batches, quantities):
            batch.quantity_in_stock = quantity

    manager.orders.clear()