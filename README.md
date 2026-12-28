# Pharmacy Inventory & Prescription Management System

A standalone enterprise healthcare platform for managing pharmaceuticals, prescription validation, batch expiry audits, and insurance claim co-payments.

## Architecture
* `models.py`: Medication entities, batch tracking, prescriptions, and insurance schemes.
* `exceptions.py`: Domain validation, inventory stockout, and drug safety exceptions.
* `services.py`: Insurance co-payment calculator and automated dispensing coordinator.
* `tests/`: Comprehensive unit, boundary condition, and parameterized test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest
