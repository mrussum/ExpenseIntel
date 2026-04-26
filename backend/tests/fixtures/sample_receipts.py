"""Reusable receipt fixtures for tests and the frontend SampleLoader."""

RESTAURANT_RECEIPT = """NOBU LONDON
19 Old Park Lane
London W1K 1LB
VAT Reg: GB 123 4567 89

Date: 2025-03-14   Time: 20:42
Server: Marco           Covers: 3
Reference: T-2839

Black Cod Miso              42.00
Yellowtail Sashimi          28.00
Tempura Selection           24.00
Wagyu Tataki                36.00
Bottle of Sake              35.00
2x Mojito                    nullable

Subtotal                  £165.00
VAT (20%)                  £33.00
TOTAL                     £198.00

Paid: Visa **** 4521
Thank you for dining at Nobu
"""

TRAIN_RECEIPT = """LNER — London North Eastern Railway
e-Ticket Confirmation

Booking Ref: LNER-7824-EX
Date: 2025-03-12

London Kings Cross  →  Edinburgh Waverley
Departure: 09:00    Arrival: 13:23
Class: Standard

Adult Anytime Single        £67.50

VAT (0%)                     £0.00
Total                       £67.50

Card: MasterCard **** 1187
"""

HOTEL_RECEIPT = """PREMIER PARK HOTEL — MANCHESTER
Folio: PPM-2025-99812
Guest: A Roberts
Check-in: 2025-03-09  Check-out: 2025-03-11
VAT Reg: GB 887 6543 21

Room (2 nights @ £180)         360.00
Breakfast x 2                   30.00
Minibar — Drinks                12.50
Spa Treatment                   45.00
Laundry                          9.00

Subtotal                       £342.50
VAT (20%)                       £68.50
TOTAL                          £411.00

Paid: Amex **** 9032
"""

SAMPLES = {
    "restaurant": RESTAURANT_RECEIPT,
    "train": TRAIN_RECEIPT,
    "hotel": HOTEL_RECEIPT,
}
