class PharmacyException(Exception):
    """Base domain exception for pharmacy operations."""
    pass

class ValidationError(PharmacyException):
    pass

class ExpiredMedicationError(PharmacyException):
    pass

class InsufficientStockError(PharmacyException):
    pass

class PrescriptionRequiredError(PharmacyException):
    pass

class PrescriptionAlreadyDispensedError(PharmacyException):
    pass
