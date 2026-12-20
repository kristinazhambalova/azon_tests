from decimal import Decimal
import uuid

class TestProducts:

    def test_get_products_returns_paginated_catalog(self, api_manager):
        response = api_manager.products_api.get_products()

        data = response.json()
        assert data["total"] > 0
        assert len(data["items"]) <= data["size"]

    def test_products_price_filter(self, api_manager):
        response = api_manager.products_api.get_products(
            params={"price_min": 5000, "size": 100}
        )

        products = response.json()["items"]
        assert products, "Ожидали хотя бы один товар дороже 5000"
        for product in products:
            # цена приходит строкой - деньги сравниваем через Decimal (Тема 8)
            assert Decimal(product["price"]) >= 5000

    def test_get_product_by_id(self, api_manager):
        response_item = api_manager.products_api.get_products(
            params={"size": 1}
        )
        product_id = response_item.json()["items"][0]["id"]

        response = api_manager.products_api.get_product(product_id)

        assert response.json()["id"] == product_id, f"Ожидали товар с product_id = {product_id}, получили {response.json()["id"]}"

    def test_get_product_card_with_wrong_id(self, api_manager):
        response = api_manager.products_api.get_product(product_id=uuid.uuid4(), expected_status=404)

        assert response.json()["error"]["code"] == "PRODUCT_NOT_FOUND"

