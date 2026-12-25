import csv
import logging
from datetime import date
from decimal import Decimal, InvalidOperation

# Configure logging
logging.basicConfig(
    filename="invoice_parser.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

INPUT_FILE = "practice-data.csv"
OUTPUT_FILE = "invoice-output.csv"
TEST_FILE = "validation-template.csv"

REQUIRED_FIELDS = [
    "invoice_id",
    "date",
    "customer_code",
    "quantity",
    "unit_price",
    "tax_rate"
]


def validate_invoice(row):
    errors = []

    # Check required fields
    for field in REQUIRED_FIELDS:
        if not row.get(field, "").strip():
            errors.append(f"Missing {field}")

    # Stop further checks if required fields are missing
    if errors:
        return errors

    # Check invoice date
    try:
        date.fromisoformat(row["date"])
    except ValueError:
        errors.append("Invalid date format")

    # Check quantity
    try:
        quantity = int(row["quantity"])
        if quantity <= 0:
            errors.append("Quantity must be greater than zero")
    except ValueError:
        errors.append("Quantity must be an integer")

    # Check unit price
    try:
        price = Decimal(row["unit_price"])
        if not price.is_finite() or price < 0:
            errors.append("Unit price must be non-negative")
    except InvalidOperation:
        errors.append("Invalid unit price")

    # Check tax rate
    try:
        tax = Decimal(row["tax_rate"])
        if not tax.is_finite() or tax < 0 or tax > 100:
            errors.append("Tax rate must be between 0 and 100")
    except InvalidOperation:
        errors.append("Invalid tax rate")

    return errors


def run_tests():
    tests = [
        {
            "test_id": "T01",
            "test_case": "Normal input",
            "data": {
                "invoice_id": "INV001",
                "date": "2026-01-01",
                "customer_code": "C001",
                "quantity": "2",
                "unit_price": "100",
                "tax_rate": "10"
            },
            "expected": "Valid"
        },
        {
            "test_id": "T02",
            "test_case": "Missing or empty input",
            "data": {
                "invoice_id": "INV002",
                "date": "2026-01-02",
                "customer_code": "",
                "quantity": "2",
                "unit_price": "100",
                "tax_rate": "10"
            },
            "expected": "Invalid"
        },
        {
            "test_id": "T03",
            "test_case": "Constraint violation",
            "data": {
                "invoice_id": "INV003",
                "date": "2026-01-03",
                "customer_code": "C003",
                "quantity": "0",
                "unit_price": "100",
                "tax_rate": "10"
            },
            "expected": "Invalid"
        }
    ]

    results = []

    for test in tests:
        errors = validate_invoice(test["data"])
        observed = "Valid" if not errors else "Invalid"
        passed = observed == test["expected"]

        results.append({
            "test_id": test["test_id"],
            "test_case": test["test_case"],
            "expected": test["expected"],
            "observed": observed,
            "pass_fail": "PASS" if passed else "FAIL",
            "evidence": "; ".join(errors) if errors else "No errors"
        })

    # Update the supplied validation template
    with open(TEST_FILE, "r", newline="", encoding="utf-8-sig") as file:
        template = list(csv.DictReader(file))

    results_by_id = {r["test_id"]: r for r in results}

    for row in template:
        result = results_by_id.get(row["test_id"])
        if result:
            row.update(result)

    with open(TEST_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "test_id", "test_case", "expected",
                "observed", "pass_fail", "evidence"
            ]
        )
        writer.writeheader()
        writer.writerows(template)

    return results


def main():
    valid_count = 0
    invalid_count = 0

    with open(INPUT_FILE, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != REQUIRED_FIELDS:
            raise ValueError("CSV columns do not match expected fields")

        with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as output:
            fieldnames = REQUIRED_FIELDS + [
                "validation_status", "errors"
            ]

            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()

            for row in reader:
                errors = validate_invoice(row)

                if errors:
                    status = "INVALID"
                    invalid_count += 1
                    logging.warning(
                        "Invoice %s: %s",
                        row["invoice_id"],
                        "; ".join(errors)
                    )
                else:
                    status = "VALID"
                    valid_count += 1
                    logging.info(
                        "Invoice %s validated successfully",
                        row["invoice_id"]
                    )

                row["validation_status"] = status
                row["errors"] = "; ".join(errors)
                writer.writerow(row)

    test_results = run_tests()

    print("Invoice parsing completed!")
    print("Valid invoices:", valid_count)
    print("Invalid invoices:", invalid_count)
    print("Output file:", OUTPUT_FILE)
    print("Log file: invoice_parser.log")

    print("\nTest Results:")
    for result in test_results:
        print(result["test_id"], result["pass_fail"])


if __name__ == "__main__":
    main()