import pytest
import allure

from receipt import Service, calculate_total, generate_receipt, ReceiptError


@allure.feature("Кассовый модуль")
class TestReceipt:

    @allure.story("Расчёт стоимости")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_calculate_total_with_discount_and_vat(self):
        services = [
            Service("Бассейн", 1000),
            Service("Тренажёрный зал", 2000),
        ]

        with allure.step("Добавление услуги"):
            assert len(services) == 2

        with allure.step("Расчёт итога"):
            result = calculate_total(services, discount=10)

        assert result["subtotal"] == 3000
        assert result["discount"] == 300
        assert result["vat"] == 540
        assert result["total"] == 3240

    @allure.story("Валидация")
    @pytest.mark.parametrize(
        "services, discount",
        [
            ([Service("Бассейн", -100)], 0),
            ([], 0),
            ([Service("Зал", 1000)], 60),
        ],
    )
    def test_invalid_data_validation(self, services, discount):
        with pytest.raises(ReceiptError):
            calculate_total(services, discount)

    @allure.story("Способ оплаты")
    @pytest.mark.parametrize("payment_method", ["cash", "card", "online"])
    def test_receipt_generation_with_payment_methods(self, payment_method):
        services = [Service("Групповое занятие", 1500)]

        receipt = generate_receipt(
            services,
            discount=5,
            payment_method=payment_method,
        )

        assert f"Оплата: {payment_method}" in receipt
        assert "ИТОГО:" in receipt

    @allure.story("Граничные случаи")
    def test_single_service_boundary_case(self):
        services = [Service("Бассейн", 500)]
        result = calculate_total(services)

        assert result["subtotal"] == 500
        assert result["total"] == 600

    @allure.story("Граничные случаи")
    def test_max_discount_boundary_case(self):
        services = [Service("Персональная тренировка", 4000)]
        result = calculate_total(services, discount=50)

        assert result["discount"] == 2000
        assert result["total"] == 2400

    @allure.story("Граничные случаи")
    def test_zero_vat_boundary_case(self):
        services = [Service("Аренда шкафчика", 300)]
        result = calculate_total(services, vat_rate=0)

        assert result["vat"] == 0
        assert result["total"] == 300

    @allure.story("Граничные случаи")
    def test_long_service_name(self):
        long_name = "Очень длинное название услуги для проверки отображения в чеке"
        services = [Service(long_name, 999)]

        receipt = generate_receipt(services)

        assert "ИТОГО:" in receipt
        assert "999.00" in receipt