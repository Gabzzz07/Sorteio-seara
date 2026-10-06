import random

from django.db import transaction

from .models import Invoice, LuckyNumber, Promotion


@transaction.atomic
def process_invoice_and_generate_coupon(invoice_id, promotion):

    invoice = Invoice.objects.get(id=invoice_id)

    promotion = Promotion.objects.select_for_update().get(
        id=promotion.id
    )

    total_lucky_numbers = 0

    for item in invoice.items.all():
        product = item.product

        if product.is_accelerator:
            total_lucky_numbers += item.quantity * product.multiplier
        else:
            total_lucky_numbers += item.quantity

    invoice.coupon_code = f"CP-{invoice.invoice_number}"
    invoice.number_quantity = total_lucky_numbers

    invoice.save(
        update_fields=['coupon_code', 'number_quantity']
    )

    existing_numbers = set(
        LuckyNumber.objects.values_list('number', flat=True)
    )

    series_digits = len(str(promotion.max_series))
    batch_digits = len(str(promotion.max_batch))
    series_digits = len(str(promotion.max_series))

    lucky_numbers_to_create = []

    for _ in range(total_lucky_numbers):

        promotion.current_batch += 1

        if promotion.current_batch > promotion.max_batch:
            promotion.current_batch = 1

        batch_str = f"{promotion.current_batch:0{batch_digits}d}"

        while True:
            random_sequence = f"{random.randint(0, promotion.max_series):0{series_digits}d}"

            full_lucky_number = f"{batch_str}.{random_sequence}"

            if full_lucky_number not in existing_numbers:
                break

        existing_numbers.add(full_lucky_number)

        lucky_numbers_to_create.append(
            LuckyNumber(
                user=invoice.user,
                invoice=invoice,
                number=full_lucky_number,
            )
        )

    promotion.save(
        update_fields=['current_batch']
    )

    LuckyNumber.objects.bulk_create(
        lucky_numbers_to_create
    )

    return invoice