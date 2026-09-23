import random

from django.db import transaction

from .models import Invoice, LuckyNumber, Promotion


@transaction.atomic
def process_invoice_and_generate_coupon(invoice_id, promotion):
    invoice = Invoice.objects.get(id=invoice_id)

    # Bloqueia a promoção durante a transação para evitar
    # duas requisições usando o mesmo lote ao mesmo tempo.
    promotion = Promotion.objects.select_for_update().get(
        id=promotion.id
    )

    # Avança o lote
    promotion.current_batch += 1

    if promotion.current_batch > promotion.max_series:
        raise ValueError(
            "O limite de lotes da promoção foi atingido."
        )

    promotion.save(update_fields=['current_batch'])

    total_lucky_numbers = 0

    # Calcula a quantidade de Lucky Numbers
    for item in invoice.items.all():
        product = item.product

        if product.is_accelerator:
            total_lucky_numbers += (
                item.quantity * product.multiplier
            )
        else:
            total_lucky_numbers += item.quantity

    # Gera os dados do cupom diretamente na Invoice
    invoice.coupon_code = f"CP-{invoice.invoice_number}"
    invoice.number_quantity = total_lucky_numbers

    invoice.save(
        update_fields=[
            'coupon_code',
            'number_quantity',
        ]
    )

    # Formato do lote: 01, 02, 03...
    batch_str = f"{promotion.current_batch:02d}"

    # Busca números já existentes
    existing_numbers = set(
        LuckyNumber.objects.values_list(
            'number',
            flat=True
        )
    )

    lucky_numbers_to_create = []

    while len(lucky_numbers_to_create) < total_lucky_numbers:
        random_sequence = f"{random.randint(0, 99999999):08d}"

        full_lucky_number = (
            f"{batch_str}.{random_sequence}"
        )

        if full_lucky_number not in existing_numbers:
            existing_numbers.add(full_lucky_number)

            lucky_numbers_to_create.append(
                LuckyNumber(
                    user=invoice.user,
                    invoice=invoice,
                    number=full_lucky_number,
                )
            )

    LuckyNumber.objects.bulk_create(
        lucky_numbers_to_create
    )

    return invoice