import uuid

from faker import Faker

fake = Faker("en_US")


class DataGenerator:

    @staticmethod
    def generate_email():
        # uuid4 гарантирует уникальность даже на общем стенде - приём из Темы 8
        return f"student-{uuid.uuid4().hex[:8]}@example.com"

    @staticmethod
    def generate_password():
        return fake.password(length=12)

    @staticmethod
    def generate_full_name():
        return fake.name()

    @staticmethod
    def generate_phrase():
        return fake.catch_phrase()

    @staticmethod
    def generate_sku() -> str:
        return fake.uuid4()

    @staticmethod
    def generate_price() -> float:
        return fake.random_int(min=1, max=100000000) / 100

    @staticmethod
    def generate_stock() -> int:
        return fake.random_int(min=1, max=1000000)

    @staticmethod
    def generate_word():
        return f'{fake.word()}-{fake.uuid4()}'
