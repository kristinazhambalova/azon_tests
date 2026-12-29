from utils.data_generator import DataGenerator


class ProductData:
    """Object Mother для тел запросов Products API."""

    @staticmethod
    def product_data(category_id) -> dict:
        return {
            "name": DataGenerator.generate_phrase(),
            "sku": DataGenerator.generate_sku(),
            "description": DataGenerator.generate_phrase(),
            "price": DataGenerator.generate_price(),
            "stock": DataGenerator.generate_stock(),
            "category_id": category_id,
        }

    @staticmethod
    def category_data() -> dict:
        return {
            "name": DataGenerator.generate_word(),
            "description": DataGenerator.generate_phrase(),
        }

    @staticmethod
    def change_product_info(category_id) -> dict:
        return {
            "name": DataGenerator.generate_phrase(),
            "description": DataGenerator.generate_phrase(),
            "stock": DataGenerator.generate_stock(),
            "category_id": category_id,
        }

    @staticmethod
    def change_product_price() -> dict:
        return {"price": DataGenerator.generate_price()}