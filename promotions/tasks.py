from .models import Promotion
from .services import process_invoice_and_generate_coupon


def generate_lucky_numbers(invoice_id, promotion_id):
    promotion = Promotion.objects.get(id=promotion_id)

    process_invoice_and_generate_coupon(
        invoice_id=invoice_id,
        promotion=promotion,
    )