from decimal import Decimal
import uuid

from data.products import ProductData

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

    def test_create_product_by_manager(self, created_product):
        product_data = created_product["request"]
        response = created_product["response"]

        assert response["name"] == product_data["name"], f"Ожидали {product_data['name']}, получили {response['name']}"
        assert response["sku"] == product_data["sku"], f"Ожидали {product_data['sku']}, получили {response['sku']}"
        assert response["description"] == product_data["description"], f"Ожидали {product_data['description']}, получили {response['description']}"
        assert Decimal(str(response["price"])) == Decimal(str(product_data["price"])), f"Ожидали {product_data['price']}, получили {response['price']}"
        assert response["stock"] == product_data["stock"], f"Ожидали {product_data['stock']}, получили {response['stock']}"
        assert response["category_id"] == product_data["category_id"], f"Ожидали {product_data['category_id']}, получили {response['category_id']}"
        assert response["id"], "Отсутствует id товара"

    def test_update_product_info_by_manager(self, created_product, api_manager_for_manager):
        category_id = api_manager_for_manager.categories_api.get_categories().json()[1]["id"]
        product_data = ProductData.change_product_info(category_id)

        response = api_manager_for_manager.products_api.update_product_info(new_product_data=product_data, product_id=created_product["response"]["id"]).json()

        assert response["name"] == product_data["name"], f"Ожидали {product_data['name']}, получили {response['name']}"
        assert response["description"] == product_data["description"], f"Ожидали {product_data['description']}, получили {response['description']}"
        assert response["stock"] == product_data["stock"], f"Ожидали {product_data['stock']}, получили {response['stock']}"
        assert response["category_id"] == category_id, f"Ожидали {category_id}, получили {response['category_id']}"

    def test_update_product_price_by_admin(self, api_manager_for_admin, created_product):
        product_price = ProductData.change_product_price()

        response = api_manager_for_admin.products_api.update_product_price(product_id=created_product["response"]["id"], new_product_price=product_price).json()

        assert Decimal(str(response["price"])) == Decimal(str(product_price["price"])),  f"Ожидали {product_price['price']}, получили {response['price']}"

    def test_delete_product_by_admin(self, api_manager_for_admin, created_product):
        product_id = created_product["response"]["id"]

        api_manager_for_admin.products_api.delete_product(product_id=product_id)
        response = api_manager_for_admin.products_api.get_product(product_id).json()

        assert response["is_available"] is False, f'Ожидали "is_available": false, получили {response["is_available"]}'

    def test_delete_product_by_manager(self, api_manager_for_manager, created_product):
        product_id = created_product["response"]["id"]

        response = api_manager_for_manager.products_api.delete_product(product_id=product_id, expected_status=403)
        get_response = api_manager_for_manager.products_api.get_product(product_id).json()

        assert response.json()["error"]["code"] == "FORBIDDEN"
        assert get_response["id"] == product_id
        assert get_response["is_available"]

    def test_create_product_without_token(self, api_manager, existing_category_id):
        category_id = existing_category_id

        product_data = ProductData.product_data(category_id)
        response = api_manager.products_api.create_product(product_data=product_data, expected_status=401)

        assert response.json()["error"]["code"] == "TOKEN_MISSING"

    def test_create_product_sku_exist(self, created_product, existing_category_id, api_manager_for_manager):
        product_sku = created_product["response"]["sku"]

        product_data = ProductData.product_data(existing_category_id)
        product_data["sku"] = product_sku

        response = api_manager_for_manager.products_api.create_product(product_data=product_data, expected_status=409)

        assert response.json()["error"]["code"] == "SKU_EXISTS"
