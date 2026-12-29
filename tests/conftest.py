import pytest
import requests

from api.api_manager import ApiManager
from data.users import UserData
from data.products import ProductData
from config.credentials import MANAGER_INVITE_CODE, ADMIN_INVITE_CODE

@pytest.fixture(scope="function")
def api_manager():
    session = requests.Session()
    yield ApiManager(session)
    session.close()


@pytest.fixture(scope="function")
def registered_user(api_manager):
    user_data = UserData.registration_data()
    response = api_manager.auth_api.register_user(user_data)
    return {**user_data, "id": response.json()["id"]}


@pytest.fixture(scope="function")
def authenticated_user(api_manager):
    user_data = UserData.registration_data()
    register_response = api_manager.auth_api.register_user(user_data)

    api_manager.auth_api.authenticate((user_data["email"], user_data["password"]))

    return {**user_data, "id": register_response.json()["id"]}


@pytest.fixture(scope="function")
def api_manager_for_manager():
    manager_session = requests.Session()
    yield ApiManager(manager_session)
    manager_session.close()


@pytest.fixture(scope="function")
def registered_manager(api_manager_for_manager):
    user_data = UserData.registration_data()
    user_data["invite_code"] = MANAGER_INVITE_CODE
    response = api_manager_for_manager.auth_api.register_user(user_data)
    return {**user_data, "id": response.json()["id"]}


@pytest.fixture(scope="function")
def authenticated_manager(api_manager_for_manager):
    user_data = UserData.registration_data()
    user_data["invite_code"] = MANAGER_INVITE_CODE
    register_response = api_manager_for_manager.auth_api.register_user(user_data)

    api_manager_for_manager.auth_api.authenticate((user_data["email"], user_data["password"]))

    return {**user_data, "id": register_response.json()["id"]}


@pytest.fixture(scope="function")
def api_manager_for_admin():
    admin_session = requests.Session()
    yield ApiManager(admin_session)
    admin_session.close()


@pytest.fixture(scope="function")
def registered_admin(api_manager_for_admin):
    user_data = UserData.registration_data()
    user_data["invite_code"] = ADMIN_INVITE_CODE
    response = api_manager_for_admin.auth_api.register_user(user_data)
    return {**user_data, "id": response.json()["id"]}


@pytest.fixture(scope="function")
def authenticated_admin(api_manager_for_admin):
    user_data = UserData.registration_data()
    user_data["invite_code"] = ADMIN_INVITE_CODE
    register_response = api_manager_for_admin.auth_api.register_user(user_data)

    api_manager_for_admin.auth_api.authenticate((user_data["email"], user_data["password"]))

    return {**user_data, "id": register_response.json()["id"]}


@pytest.fixture(scope="function")
def existing_category_id(api_manager):
    return api_manager.categories_api.get_categories().json()[0]["id"]


@pytest.fixture(scope="function")
def created_product(api_manager_for_manager, authenticated_manager, api_manager_for_admin, authenticated_admin, existing_category_id):
    product_data = ProductData.product_data(existing_category_id)
    response = api_manager_for_manager.products_api.create_product(product_data=product_data).json()

    yield {
        "request": product_data,
        "response": response
    }

    product = api_manager_for_admin.products_api.get_product(response["id"]).json()

    if product["is_available"]:
        api_manager_for_admin.products_api.delete_product(response["id"])

