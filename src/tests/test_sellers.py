import pytest
from fastapi import status
from sqlalchemy import select

from src.models.books import Book
from src.models.sellers import Seller

API_V1_URL_PREFIX = "/api/v1/seller"


@pytest.mark.asyncio()
async def test_create_seller(async_client):
    data = {
        "first_name": "Ivan",
        "last_name": "Petrov",
        "email": "ivan.petrov@test.com",
        "password": "qwerty123",
    }
    response = await async_client.post(f"{API_V1_URL_PREFIX}/", json=data)

    assert response.status_code == status.HTTP_201_CREATED

    result_data = response.json()

    resp_seller_id = result_data.pop("id", None)
    assert resp_seller_id is not None, "Seller id not returned from endpoint"

    assert "password" not in result_data

    assert result_data == {
        "first_name": "Ivan",
        "last_name": "Petrov",
        "email": "ivan.petrov@test.com",
    }


@pytest.mark.asyncio()
async def test_get_sellers(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        email="ivan.petrov@test.com",
        password="12345",
    )
    seller_2 = Seller(
        first_name="Petr",
        last_name="Sidorov",
        email="petr.sidorov@test.com",
        password="54321",
    )

    db_session.add_all([seller, seller_2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/")

    assert response.status_code == status.HTTP_200_OK

    assert len(response.json()["sellers"]) == 2

    assert response.json() == {
        "sellers": [
            {
                "id": seller.id,
                "first_name": "Ivan",
                "last_name": "Petrov",
                "email": "ivan.petrov@test.com",
            },
            {
                "id": seller_2.id,
                "first_name": "Petr",
                "last_name": "Sidorov",
                "email": "petr.sidorov@test.com",
            },
        ]
    }


@pytest.mark.asyncio()
async def test_get_single_seller(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        email="ivan.petrov@test.com",
        password="12345",
    )

    db_session.add(seller)
    await db_session.flush()

    book = Book(
        author="Pushkin",
        title="Eugeny Onegin",
        year=2021,
        pages=104,
        seller_id=seller.id,
    )
    book_2 = Book(
        author="Lermontov",
        title="Mziri",
        year=2022,
        pages=108,
        seller_id=seller.id,
    )

    db_session.add_all([book, book_2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_200_OK

    assert response.json() == {
        "id": seller.id,
        "first_name": "Ivan",
        "last_name": "Petrov",
        "email": "ivan.petrov@test.com",
        "books": [
            {
                "id": book.id,
                "title": "Eugeny Onegin",
                "author": "Pushkin",
                "year": 2021,
                "pages": 104,
                "seller_id": seller.id,
            },
            {
                "id": book_2.id,
                "title": "Mziri",
                "author": "Lermontov",
                "year": 2022,
                "pages": 108,
                "seller_id": seller.id,
            },
        ],
    }


@pytest.mark.asyncio()
async def test_get_single_seller_with_wrong_id(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        email="ivan.petrov@test.com",
        password="12345",
    )

    db_session.add(seller)
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/426548")

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio()
async def test_update_seller(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        email="ivan.petrov@test.com",
        password="12345",
    )

    db_session.add(seller)
    await db_session.flush()

    data = {
        "id": seller.id,
        "first_name": "Petr",
        "last_name": "Sidorov",
        "email": "petr.sidorov@test.com",
    }

    response = await async_client.put(
        f"{API_V1_URL_PREFIX}/{seller.id}",
        json=data,
    )

    assert response.status_code == status.HTTP_200_OK
    await db_session.flush()

    res = await db_session.get(Seller, seller.id)
    assert res.first_name == "Petr"
    assert res.last_name == "Sidorov"
    assert res.email == "petr.sidorov@test.com"
    assert res.password == "12345"
    assert res.id == seller.id


@pytest.mark.asyncio()
async def test_patch_seller(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        email="ivan.petrov@test.com",
        password="12345",
    )

    db_session.add(seller)
    await db_session.flush()

    data = {
        "first_name": "Petr",
    }

    response = await async_client.patch(
        f"{API_V1_URL_PREFIX}/{seller.id}",
        json=data,
    )

    assert response.status_code == status.HTTP_200_OK
    await db_session.flush()

    res = await db_session.get(Seller, seller.id)
    assert res.first_name == "Petr"
    assert res.last_name == "Petrov"
    assert res.email == "ivan.petrov@test.com"
    assert res.password == "12345"
    assert res.id == seller.id


@pytest.mark.asyncio()
async def test_delete_seller(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        email="ivan.petrov@test.com",
        password="12345",
    )

    db_session.add(seller)
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    await db_session.flush()
    all_sellers = await db_session.execute(select(Seller))
    res = all_sellers.scalars().all()

    assert len(res) == 0


@pytest.mark.asyncio()
async def test_delete_seller_with_invalid_seller_id(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        email="ivan.petrov@test.com",
        password="12345",
    )

    db_session.add(seller)
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id + 1}")

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio()
async def test_delete_seller_delete_his_books(db_session, async_client):
    seller = Seller(
        first_name="Ivan",
        last_name="Petrov",
        email="ivan.petrov@test.com",
        password="12345",
    )

    db_session.add(seller)
    await db_session.flush()

    book = Book(
        author="Pushkin",
        title="Eugeny Onegin",
        year=2021,
        pages=104,
        seller_id=seller.id,
    )
    book_2 = Book(
        author="Lermontov",
        title="Mziri",
        year=2022,
        pages=108,
        seller_id=seller.id,
    )

    db_session.add_all([book, book_2])
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    await db_session.flush()

    all_sellers = await db_session.execute(select(Seller))
    sellers_res = all_sellers.scalars().all()

    all_books = await db_session.execute(select(Book))
    books_res = all_books.scalars().all()

    assert len(sellers_res) == 0
    assert len(books_res) == 0