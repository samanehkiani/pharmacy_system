import pytest
from datetime import date
from exceptions import (
    ValidationError, InsufficientStockError, 
    PrescriptionRequiredError, PrescriptionAlreadyDispensedError
)
from models import PrescriptionOrder, PrescriptionItem, InsurancePolicy
from services import InsuranceBillingEngine, InventoryDispensingManager

@pytest.mark.parametrize("total,coverage,limit,is_controlled,expected_copay", [
    (100.0, 0.70, 500.0, False, 30.0),    # 70% covered, patient pays 30
    (500.0, 0.80, 200.0, False, 300.0),   # 80% is 400, capped at 200, patient pays 300
    (100.0, 0.50, 500.0, True, 70.0),     # 50 covered + 15 controlled surcharge
])
def test_insurance_copay_calculation(total, coverage, limit, is_controlled, expected_copay):
    policy = InsurancePolicy(coverage_ratio=coverage, max_claim_limit=limit)
    copay = InsuranceBillingEngine.compute_patient_copay(total, policy, is_controlled)
    assert copay == expected_copay

def test_dispense_prescription_success(amoxicillin_antibiotic, gold_insurance):
    manager = InventoryDispensingManager()
    manager.register_medication(amoxicillin_antibiotic)

    order = PrescriptionOrder(
        patient_ssn="999-11-2222",
        doctor_registration="DOC-MED-441",
        items=[PrescriptionItem(medication_id=amoxicillin_antibiotic.id, prescribed_quantity=2, dosage_instructions="Twice daily")],
        insurance=gold_insurance
    )

    copay = manager.dispense_prescription(order, current_date=date(2025, 1, 1))
    assert copay == 8.0  # 40 total * 0.80 = 32 covered -> 8 copay
    assert amoxicillin_antibiotic.batches[0].quantity_in_stock == 48

def test_expired_batches_refused(amoxicillin_antibiotic):
    amoxicillin_antibiotic.batches[0].expiration_date = date(2024, 1, 1) # Expired
    manager = InventoryDispensingManager()
    manager.register_medication(amoxicillin_antibiotic)

    order = PrescriptionOrder(
        patient_ssn="111-22-3333",
        doctor_registration="DOC-99",
        items=[PrescriptionItem(medication_id=amoxicillin_antibiotic.id, prescribed_quantity=1, dosage_instructions="1/day")]
    )

    with pytest.raises(InsufficientStockError):
        manager.dispense_prescription(order, current_date=date(2025, 1, 1))

def test_controlled_substance_requires_doctor(morphine_controlled):
    manager = InventoryDispensingManager()
    manager.register_medication(morphine_controlled)

    order = PrescriptionOrder(
        patient_ssn="123-45-6789",
        doctor_registration="",  # Missing doctor license
        items=[PrescriptionItem(medication_id=morphine_controlled.id, prescribed_quantity=1, dosage_instructions="Emergency")]
    )

    with pytest.raises(PrescriptionRequiredError):
        manager.dispense_prescription(order, current_date=date(2025, 1, 1))

@pytest.mark.parametrize("total,coverage,limit,is_controlled,expected_copay", [
    (0.0, 0.70, 500.0, False, 0.0),        # empty invoice
    (1000.0, 0.90, 100.0, True, 920.0),    # cap 100 + surcharge 20
    (200.0, 0.0, 500.0, False, 200.0),     # no coverage
    (200.0, 1.0, 500.0, True, 20.0),       # full coverage, surcharge only
    (5000.0, 0.90, 9999.0, False, 4000.0), # global ceiling 1000
])
def test_copay_edge_cases(total, coverage, limit, is_controlled, expected_copay):
    policy = InsurancePolicy(coverage_ratio=coverage, max_claim_limit=limit)
    assert InsuranceBillingEngine.compute_patient_copay(total, policy, is_controlled) == expected_copay

def test_copay_without_insurance():
    assert InsuranceBillingEngine.compute_patient_copay(100.0, None, False) == 100.0

def test_negative_total_rejected():
    with pytest.raises(ValidationError):
        InsuranceBillingEngine.compute_patient_copay(-1.0, None, False)
