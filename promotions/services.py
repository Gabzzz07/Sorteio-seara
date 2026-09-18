import random
from django.db import transaction
from .models import Coupon, Invoice, LuckyNumber


@transaction.atomic
def process_invoice_and_generate_coupon(invoice_id, promotion):
    invoice = Invoice.objects.get(id=invoice_id)
    total_lucky_numbers = 0

    # Percorre todos os itens da Nota Fiscal e calcula os aceleradores
    for item in invoice.items.all():
        product = item.product

        if product.is_accelerator:
            total_lucky_numbers += item.quantity * product.multiplier
        else:
            total_lucky_numbers += item.quantity

    # Cria o cupom
    coupon = Coupon.objects.create(
        user=invoice.user,
        promotion=promotion,
        invoice=invoice,
        coupon_code=f"CP-{invoice.invoice_number}",
        number_quantity=total_lucky_numbers,
    )

    # Formata os 2 dígitos do lote vindo do model Promotion (ex: 0 -> "00", 1 -> "01")
    batch_str = f"{promotion.current_batch:02d}"

    # Busca os números da sorte já existentes para esta promoção
    existing_numbers = set(
        LuckyNumber.objects.filter(coupon__promotion=promotion).values_list(
            'number', flat=True
        )
    )

    lucky_numbers_to_create = []

    # Gera a quantidade necessária de números da sorte
    while len(lucky_numbers_to_create) < total_lucky_numbers:
        # Gera o número aleatório de 8 DÍGITOS (entre 0 e 99.999.999)
        random_sequence = f"{random.randint(0, 99999999):08d}"

        # Monta o formato final: LOTE.8_DIGITOS (ex: "01.00004829")
        full_lucky_number = f"{batch_str}.{random_sequence}"

        # Garante que o número completo não é duplicado
        if full_lucky_number not in existing_numbers:
            existing_numbers.add(full_lucky_number)
            lucky_numbers_to_create.append(
                LuckyNumber(
                    user=invoice.user,  # Atribuição obrigatória exigida pelo LuckyNumber Model
                    coupon=coupon,
                    number=full_lucky_number,
                )
            )

    # Insere em lote no banco de dados com alta performance
    LuckyNumber.objects.bulk_create(lucky_numbers_to_create)

    return coupon