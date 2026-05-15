from dataclasses import dataclass
from typing import List

VAT_RATE = 0.20
MAX_DISCOUNT = 50
VALID_PAYMENT_METHODS = ["cash", "card", "online"]


@dataclass
class Service:
    name: str
    price: float


class ReceiptError(ValueError):
    pass


def validate_services(services: List[Service]):
    if not services:
        raise ReceiptError("Корзина не должна быть пустой")

    for service in services:
        if not service.name.strip():
            raise ReceiptError("Название услуги не может быть пустым")
        if service.price < 0:
            raise ReceiptError("Цена не может быть отрицательной")


def validate_discount(discount: float):
    if discount < 0 or discount > MAX_DISCOUNT:
        raise ReceiptError("Скидка должна быть в диапазоне 0-50%")


def calculate_total(services: List[Service], discount=0, vat_rate=VAT_RATE):
    validate_services(services)
    validate_discount(discount)

    subtotal = sum(service.price for service in services)
    discount_amount = subtotal * discount / 100
    discounted_total = subtotal - discount_amount
    vat = discounted_total * vat_rate
    total = discounted_total + vat

    return {
        "subtotal": round(subtotal, 2),
        "discount": round(discount_amount, 2),
        "vat": round(vat, 2),
        "total": round(total, 2),
    }


def generate_receipt(
    services: List[Service],
    discount=0,
    vat_rate=VAT_RATE,
    payment_method="card",
):
    if payment_method not in VALID_PAYMENT_METHODS:
        raise ReceiptError("Некорректный способ оплаты")

    totals = calculate_total(services, discount, vat_rate)

    lines = [
        "=" * 40,
        "СПОРТИВНЫЙ КОМПЛЕКС ОЛИМПИЯ",
        "=" * 40,
    ]

    for service in services:
        lines.append(f"{service.name} - {service.price:.2f}")

    lines.extend([
        "-" * 40,
        f"Подытог: {totals['subtotal']:.2f}",
        f"Скидка: -{totals['discount']:.2f}",
        f"НДС: {totals['vat']:.2f}",
        f"ИТОГО: {totals['total']:.2f}",
        f"Оплата: {payment_method}",
    ])

    return "\n".join(lines)