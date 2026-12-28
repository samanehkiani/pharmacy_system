from typing import Dict, List, Optional
from datetime import date
from exceptions import (
    ValidationError, ExpiredMedicationError,
    InsufficientStockError, PrescriptionRequiredError,
    PrescriptionAlreadyDispensedError
)
from models import (
    Medication, DrugSchedule, PrescriptionOrder,
    OrderStatus, InsurancePolicy
)


class InsuranceBillingEngine:
    CONTROLLED_DRUG_SURCHARGE = 20.0
    MAX_CLAIM_CEILING = 1000.0

    @classmethod
    def compute_patient_copay(
        cls,
        items_total: float,
        insurance: Optional[InsurancePolicy],
        contains_controlled: bool
    ) -> float:

        if items_total < 0:
            raise ValidationError("Items total cannot be negative.")
        if not insurance:
            total = items_total
        else:
            insurance_share = items_total * insurance.coverage_ratio
            actual_covered = min(
                insurance_share,
                insurance.max_claim_limit,
                cls.MAX_CLAIM_CEILING
            )
            total = items_total - actual_covered

        if contains_controlled:
            total += cls.CONTROLLED_DRUG_SURCHARGE

        return round(max(0.0, total), 2)


class InventoryDispensingManager:
    def __init__(self):
        self.inventory: Dict[str, Medication] = {}
        self.orders: List[PrescriptionOrder] = []

    def register_medication(self, med: Medication) -> None:
        self.inventory[med.id] = med

    def dispense_prescription(self, order: PrescriptionOrder, current_date: date) -> float:
        if order.status == OrderStatus.DISPENSED:
            raise PrescriptionAlreadyDispensedError("Prescription order has already been fulfilled.")
        if not order.items:
            raise ValidationError("Prescription contains no medication line items.")

        calculated_items_cost = 0.0
        contains_controlled = False

        # First pass: validate safety, stock, and expiry
        for item in order.items:
            med = self.inventory.get(item.medication_id)
            if not med:
                raise ValidationError(f"Medication {item.medication_id} does not exist.")
            if not item.dosage_instructions.strip():
                raise ValidationError("Dosage instructions are required.")
            if med.schedule == DrugSchedule.CONTROLLED_NARCOTIC:
                contains_controlled = True
                if not order.doctor_registration:
                    raise PrescriptionRequiredError("Controlled narcotics require a verified doctor registration.")

            # Validate stock against non-expired batches
            usable_stock = 0
            for batch in med.batches:
                if batch.expiration_date <= current_date:
                    continue
                usable_stock += batch.quantity_in_stock

            if usable_stock < item.prescribed_quantity:
                raise InsufficientStockError(f"Insufficient non-expired inventory for medication: {med.brand_name}.")
            calculated_items_cost += (med.unit_price * item.prescribed_quantity)

        # Second pass: deduct inventory
        for item in order.items:
            med = self.inventory[item.medication_id]
            remaining_to_deduct = item.prescribed_quantity
            for batch in sorted(med.batches, key=lambda b: b.expiration_date):
                if batch.expiration_date <= current_date or batch.quantity_in_stock == 0:
                    continue

                deduct_qty = min(batch.quantity_in_stock, remaining_to_deduct)
                batch.quantity_in_stock -= deduct_qty
                remaining_to_deduct -= deduct_qty

                if remaining_to_deduct == 0:
                    break

        copay = InsuranceBillingEngine.compute_patient_copay(
            calculated_items_cost, order.insurance, contains_controlled
        )

        order.status = OrderStatus.DISPENSED
        order.final_patient_copay = copay
        self.orders.append(order)
        return copay

    def find_expired_batches(self, current_date: date) -> list:
        return [
            b
            for m in self.inventory.values()
            for b in m.batches
            if b.expiration_date <= current_date
        ]
