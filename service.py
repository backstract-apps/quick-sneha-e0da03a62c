from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_user_addresses(
    request: Request,
    db: Session,
):

    query = db.query(models.UserAddresses)

    user_addresses_all = query.all()
    user_addresses_all = (
        [new_data.to_dict() for new_data in user_addresses_all]
        if user_addresses_all
        else user_addresses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_all": user_addresses_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_product_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductReviews)

    product_reviews_all = query.all()
    product_reviews_all = (
        [new_data.to_dict() for new_data in product_reviews_all]
        if product_reviews_all
        else product_reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_all": product_reviews_all},
    }
    return res


async def get_product_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))

    product_reviews_one = query.first()

    product_reviews_one = (
        (
            product_reviews_one.to_dict()
            if hasattr(product_reviews_one, "to_dict")
            else vars(product_reviews_one)
        )
        if product_reviews_one
        else product_reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_one": product_reviews_one},
    }
    return res


async def post_product_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductReviews,
):
    product_id: Union[int, float] = raw_data.product_id
    buyer_id: Union[int, float] = raw_data.buyer_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "buyer_id": buyer_id,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
    }
    new_product_reviews = models.ProductReviews(**record_to_be_added)
    db.add(new_product_reviews)
    db.commit()
    db.refresh(new_product_reviews)
    product_reviews_inserted_record = new_product_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_inserted_record": product_reviews_inserted_record},
    }
    return res


async def get_billing_invoices(
    request: Request,
    db: Session,
):

    query = db.query(models.BillingInvoices)

    billing_invoices_all = query.all()
    billing_invoices_all = (
        [new_data.to_dict() for new_data in billing_invoices_all]
        if billing_invoices_all
        else billing_invoices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_all": billing_invoices_all},
    }
    return res


async def get_billing_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BillingInvoices)
    query = query.filter(and_(models.BillingInvoices.id == id))

    billing_invoices_one = query.first()

    billing_invoices_one = (
        (
            billing_invoices_one.to_dict()
            if hasattr(billing_invoices_one, "to_dict")
            else vars(billing_invoices_one)
        )
        if billing_invoices_one
        else billing_invoices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_one": billing_invoices_one},
    }
    return res


async def put_product_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductReviewsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    buyer_id: Union[int, float] = raw_data.buyer_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))
    product_reviews_edited_record = query.first()

    if product_reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "buyer_id": buyer_id,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(product_reviews_edited_record, key, value)

        db.commit()

        db.refresh(product_reviews_edited_record)

        product_reviews_edited_record = (
            product_reviews_edited_record.to_dict()
            if hasattr(product_reviews_edited_record, "to_dict")
            else vars(product_reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_edited_record": product_reviews_edited_record},
    }
    return res


async def delete_product_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_reviews_deleted = record_to_delete.to_dict()
    else:
        product_reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_deleted": product_reviews_deleted},
    }
    return res


async def post_billing_invoices(
    request: Request,
    db: Session,
    raw_data: schemas.PostBillingInvoices,
):
    order_id: Union[int, float] = raw_data.order_id
    invoice_number: str = raw_data.invoice_number
    buyer_details: str = raw_data.buyer_details
    seller_details: str = raw_data.seller_details
    line_items: str = raw_data.line_items
    subtotal_amount: float = raw_data.subtotal_amount
    gst_amount: float = raw_data.gst_amount
    total_amount: float = raw_data.total_amount
    pdf_url: str = raw_data.pdf_url
    issued_at_dt: str = convert_to_datetime(raw_data.issued_at_dt)

    record_to_be_added = {
        "pdf_url": pdf_url,
        "order_id": order_id,
        "gst_amount": gst_amount,
        "line_items": line_items,
        "issued_at_dt": issued_at_dt,
        "total_amount": total_amount,
        "buyer_details": buyer_details,
        "invoice_number": invoice_number,
        "seller_details": seller_details,
        "subtotal_amount": subtotal_amount,
    }
    new_billing_invoices = models.BillingInvoices(**record_to_be_added)
    db.add(new_billing_invoices)
    db.commit()
    db.refresh(new_billing_invoices)
    billing_invoices_inserted_record = new_billing_invoices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_inserted_record": billing_invoices_inserted_record},
    }
    return res


async def get_sales_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.SalesOrderItems)

    sales_order_items_all = query.all()
    sales_order_items_all = (
        [new_data.to_dict() for new_data in sales_order_items_all]
        if sales_order_items_all
        else sales_order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_order_items_all": sales_order_items_all},
    }
    return res


async def get_catalog_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.CatalogCategories)

    catalog_categories_all = query.all()
    catalog_categories_all = (
        [new_data.to_dict() for new_data in catalog_categories_all]
        if catalog_categories_all
        else catalog_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_categories_all": catalog_categories_all},
    }
    return res


async def get_sales_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SalesOrderItems)
    query = query.filter(and_(models.SalesOrderItems.id == id))

    sales_order_items_one = query.first()

    sales_order_items_one = (
        (
            sales_order_items_one.to_dict()
            if hasattr(sales_order_items_one, "to_dict")
            else vars(sales_order_items_one)
        )
        if sales_order_items_one
        else sales_order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_order_items_one": sales_order_items_one},
    }
    return res


async def get_catalog_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogCategories)
    query = query.filter(and_(models.CatalogCategories.id == id))

    catalog_categories_one = query.first()

    catalog_categories_one = (
        (
            catalog_categories_one.to_dict()
            if hasattr(catalog_categories_one, "to_dict")
            else vars(catalog_categories_one)
        )
        if catalog_categories_one
        else catalog_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_categories_one": catalog_categories_one},
    }
    return res


async def post_sales_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostSalesOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    total_price: float = raw_data.total_price

    record_to_be_added = {
        "order_id": order_id,
        "quantity": quantity,
        "product_id": product_id,
        "unit_price": unit_price,
        "total_price": total_price,
    }
    new_sales_order_items = models.SalesOrderItems(**record_to_be_added)
    db.add(new_sales_order_items)
    db.commit()
    db.refresh(new_sales_order_items)
    sales_order_items_inserted_record = new_sales_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "sales_order_items_inserted_record": sales_order_items_inserted_record
        },
    }
    return res


async def get_negotiation_quotes(
    request: Request,
    db: Session,
):

    query = db.query(models.NegotiationQuotes)

    negotiation_quotes_all = query.all()
    negotiation_quotes_all = (
        [new_data.to_dict() for new_data in negotiation_quotes_all]
        if negotiation_quotes_all
        else negotiation_quotes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"negotiation_quotes_all": negotiation_quotes_all},
    }
    return res


async def get_negotiation_quotes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NegotiationQuotes)
    query = query.filter(and_(models.NegotiationQuotes.id == id))

    negotiation_quotes_one = query.first()

    negotiation_quotes_one = (
        (
            negotiation_quotes_one.to_dict()
            if hasattr(negotiation_quotes_one, "to_dict")
            else vars(negotiation_quotes_one)
        )
        if negotiation_quotes_one
        else negotiation_quotes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"negotiation_quotes_one": negotiation_quotes_one},
    }
    return res


async def post_negotiation_quotes(
    request: Request,
    db: Session,
    raw_data: schemas.PostNegotiationQuotes,
):
    buyer_id: Union[int, float] = raw_data.buyer_id
    seller_id: Union[int, float] = raw_data.seller_id
    product_id: Union[int, float] = raw_data.product_id
    requested_quantity: Union[int, float] = raw_data.requested_quantity
    target_price: float = raw_data.target_price
    status: str = raw_data.status
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "buyer_id": buyer_id,
        "seller_id": seller_id,
        "product_id": product_id,
        "target_price": target_price,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "requested_quantity": requested_quantity,
    }
    new_negotiation_quotes = models.NegotiationQuotes(**record_to_be_added)
    db.add(new_negotiation_quotes)
    db.commit()
    db.refresh(new_negotiation_quotes)
    negotiation_quotes_inserted_record = new_negotiation_quotes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "negotiation_quotes_inserted_record": negotiation_quotes_inserted_record
        },
    }
    return res


async def put_negotiation_quotes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNegotiationQuotesId,
):
    id: str = raw_data.id
    buyer_id: Union[int, float] = raw_data.buyer_id
    seller_id: Union[int, float] = raw_data.seller_id
    product_id: Union[int, float] = raw_data.product_id
    requested_quantity: Union[int, float] = raw_data.requested_quantity
    target_price: float = raw_data.target_price
    status: str = raw_data.status
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NegotiationQuotes)
    query = query.filter(and_(models.NegotiationQuotes.id == id))
    negotiation_quotes_edited_record = query.first()

    if negotiation_quotes_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "buyer_id": buyer_id,
            "seller_id": seller_id,
            "product_id": product_id,
            "target_price": target_price,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "requested_quantity": requested_quantity,
        }.items():
            setattr(negotiation_quotes_edited_record, key, value)

        db.commit()

        db.refresh(negotiation_quotes_edited_record)

        negotiation_quotes_edited_record = (
            negotiation_quotes_edited_record.to_dict()
            if hasattr(negotiation_quotes_edited_record, "to_dict")
            else vars(negotiation_quotes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"negotiation_quotes_edited_record": negotiation_quotes_edited_record},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def put_billing_invoices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBillingInvoicesId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    invoice_number: str = raw_data.invoice_number
    buyer_details: str = raw_data.buyer_details
    seller_details: str = raw_data.seller_details
    line_items: str = raw_data.line_items
    subtotal_amount: float = raw_data.subtotal_amount
    gst_amount: float = raw_data.gst_amount
    total_amount: float = raw_data.total_amount
    pdf_url: str = raw_data.pdf_url
    issued_at_dt: str = convert_to_datetime(raw_data.issued_at_dt)

    query = db.query(models.BillingInvoices)
    query = query.filter(and_(models.BillingInvoices.id == id))
    billing_invoices_edited_record = query.first()

    if billing_invoices_edited_record:
        for key, value in {
            "id": id,
            "pdf_url": pdf_url,
            "order_id": order_id,
            "gst_amount": gst_amount,
            "line_items": line_items,
            "issued_at_dt": issued_at_dt,
            "total_amount": total_amount,
            "buyer_details": buyer_details,
            "invoice_number": invoice_number,
            "seller_details": seller_details,
            "subtotal_amount": subtotal_amount,
        }.items():
            setattr(billing_invoices_edited_record, key, value)

        db.commit()

        db.refresh(billing_invoices_edited_record)

        billing_invoices_edited_record = (
            billing_invoices_edited_record.to_dict()
            if hasattr(billing_invoices_edited_record, "to_dict")
            else vars(billing_invoices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_edited_record": billing_invoices_edited_record},
    }
    return res


async def get_sales_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.SalesOrders)

    sales_orders_all = query.all()
    sales_orders_all = (
        [new_data.to_dict() for new_data in sales_orders_all]
        if sales_orders_all
        else sales_orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_all": sales_orders_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def delete_billing_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BillingInvoices)
    query = query.filter(and_(models.BillingInvoices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        billing_invoices_deleted = record_to_delete.to_dict()
    else:
        billing_invoices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"billing_invoices_deleted": billing_invoices_deleted},
    }
    return res


async def get_catalog_products(
    request: Request,
    db: Session,
):

    query = db.query(models.CatalogProducts)

    catalog_products_all = query.all()
    catalog_products_all = (
        [new_data.to_dict() for new_data in catalog_products_all]
        if catalog_products_all
        else catalog_products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_all": catalog_products_all},
    }
    return res


async def get_catalog_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogProducts)
    query = query.filter(and_(models.CatalogProducts.id == id))

    catalog_products_one = query.first()

    catalog_products_one = (
        (
            catalog_products_one.to_dict()
            if hasattr(catalog_products_one, "to_dict")
            else vars(catalog_products_one)
        )
        if catalog_products_one
        else catalog_products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_one": catalog_products_one},
    }
    return res


async def post_catalog_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostCatalogProducts,
):
    seller_id: Union[int, float] = raw_data.seller_id
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    description: str = raw_data.description
    sku_code: str = raw_data.sku_code
    unit_type: str = raw_data.unit_type
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    min_order_quantity: Union[int, float] = raw_data.min_order_quantity
    pricing_tiers: str = raw_data.pricing_tiers
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "sku_code": sku_code,
        "is_active": is_active,
        "seller_id": seller_id,
        "unit_type": unit_type,
        "category_id": category_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "pricing_tiers": pricing_tiers,
        "updated_at_dt": updated_at_dt,
        "stock_quantity": stock_quantity,
        "min_order_quantity": min_order_quantity,
    }
    new_catalog_products = models.CatalogProducts(**record_to_be_added)
    db.add(new_catalog_products)
    db.commit()
    db.refresh(new_catalog_products)
    catalog_products_inserted_record = new_catalog_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_inserted_record": catalog_products_inserted_record},
    }
    return res


async def put_catalog_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCatalogProductsId,
):
    id: str = raw_data.id
    seller_id: Union[int, float] = raw_data.seller_id
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    description: str = raw_data.description
    sku_code: str = raw_data.sku_code
    unit_type: str = raw_data.unit_type
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    min_order_quantity: Union[int, float] = raw_data.min_order_quantity
    pricing_tiers: str = raw_data.pricing_tiers
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CatalogProducts)
    query = query.filter(and_(models.CatalogProducts.id == id))
    catalog_products_edited_record = query.first()

    if catalog_products_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "sku_code": sku_code,
            "is_active": is_active,
            "seller_id": seller_id,
            "unit_type": unit_type,
            "category_id": category_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "pricing_tiers": pricing_tiers,
            "updated_at_dt": updated_at_dt,
            "stock_quantity": stock_quantity,
            "min_order_quantity": min_order_quantity,
        }.items():
            setattr(catalog_products_edited_record, key, value)

        db.commit()

        db.refresh(catalog_products_edited_record)

        catalog_products_edited_record = (
            catalog_products_edited_record.to_dict()
            if hasattr(catalog_products_edited_record, "to_dict")
            else vars(catalog_products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_edited_record": catalog_products_edited_record},
    }
    return res


async def get_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    user_addresses_one = query.first()

    user_addresses_one = (
        (
            user_addresses_one.to_dict()
            if hasattr(user_addresses_one, "to_dict")
            else vars(user_addresses_one)
        )
        if user_addresses_one
        else user_addresses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_one": user_addresses_one},
    }
    return res


async def post_user_addresses(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserAddresses,
):
    user_id: Union[int, float] = raw_data.user_id
    address_label: str = raw_data.address_label
    street_line1: str = raw_data.street_line1
    street_line2: str = raw_data.street_line2
    city: str = raw_data.city
    state: str = raw_data.state
    postal_code: str = raw_data.postal_code
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "city": city,
        "state": state,
        "user_id": user_id,
        "is_default": is_default,
        "postal_code": postal_code,
        "street_line1": street_line1,
        "street_line2": street_line2,
        "address_label": address_label,
        "created_at_dt": created_at_dt,
    }
    new_user_addresses = models.UserAddresses(**record_to_be_added)
    db.add(new_user_addresses)
    db.commit()
    db.refresh(new_user_addresses)
    user_addresses_inserted_record = new_user_addresses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_inserted_record": user_addresses_inserted_record},
    }
    return res


async def put_user_addresses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserAddressesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    address_label: str = raw_data.address_label
    street_line1: str = raw_data.street_line1
    street_line2: str = raw_data.street_line2
    city: str = raw_data.city
    state: str = raw_data.state
    postal_code: str = raw_data.postal_code
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))
    user_addresses_edited_record = query.first()

    if user_addresses_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "state": state,
            "user_id": user_id,
            "is_default": is_default,
            "postal_code": postal_code,
            "street_line1": street_line1,
            "street_line2": street_line2,
            "address_label": address_label,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_addresses_edited_record, key, value)

        db.commit()

        db.refresh(user_addresses_edited_record)

        user_addresses_edited_record = (
            user_addresses_edited_record.to_dict()
            if hasattr(user_addresses_edited_record, "to_dict")
            else vars(user_addresses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_edited_record": user_addresses_edited_record},
    }
    return res


async def delete_negotiation_quotes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NegotiationQuotes)
    query = query.filter(and_(models.NegotiationQuotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        negotiation_quotes_deleted = record_to_delete.to_dict()
    else:
        negotiation_quotes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"negotiation_quotes_deleted": negotiation_quotes_deleted},
    }
    return res


async def get_sales_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SalesOrders)
    query = query.filter(and_(models.SalesOrders.id == id))

    sales_orders_one = query.first()

    sales_orders_one = (
        (
            sales_orders_one.to_dict()
            if hasattr(sales_orders_one, "to_dict")
            else vars(sales_orders_one)
        )
        if sales_orders_one
        else sales_orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_one": sales_orders_one},
    }
    return res


async def post_sales_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostSalesOrders,
):
    buyer_id: Union[int, float] = raw_data.buyer_id
    address_id: Union[int, float] = raw_data.address_id
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    subtotal_amount: float = raw_data.subtotal_amount
    gst_amount: float = raw_data.gst_amount
    total_amount: float = raw_data.total_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "buyer_id": buyer_id,
        "address_id": address_id,
        "gst_amount": gst_amount,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "payment_status": payment_status,
        "subtotal_amount": subtotal_amount,
    }
    new_sales_orders = models.SalesOrders(**record_to_be_added)
    db.add(new_sales_orders)
    db.commit()
    db.refresh(new_sales_orders)
    sales_orders_inserted_record = new_sales_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_inserted_record": sales_orders_inserted_record},
    }
    return res


async def put_sales_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSalesOrdersId,
):
    id: str = raw_data.id
    buyer_id: Union[int, float] = raw_data.buyer_id
    address_id: Union[int, float] = raw_data.address_id
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    subtotal_amount: float = raw_data.subtotal_amount
    gst_amount: float = raw_data.gst_amount
    total_amount: float = raw_data.total_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SalesOrders)
    query = query.filter(and_(models.SalesOrders.id == id))
    sales_orders_edited_record = query.first()

    if sales_orders_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "buyer_id": buyer_id,
            "address_id": address_id,
            "gst_amount": gst_amount,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "payment_status": payment_status,
            "subtotal_amount": subtotal_amount,
        }.items():
            setattr(sales_orders_edited_record, key, value)

        db.commit()

        db.refresh(sales_orders_edited_record)

        sales_orders_edited_record = (
            sales_orders_edited_record.to_dict()
            if hasattr(sales_orders_edited_record, "to_dict")
            else vars(sales_orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_edited_record": sales_orders_edited_record},
    }
    return res


async def delete_sales_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SalesOrders)
    query = query.filter(and_(models.SalesOrders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sales_orders_deleted = record_to_delete.to_dict()
    else:
        sales_orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_deleted": sales_orders_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """A2GNOmTyuZwa35W1U3Sij-OsVG8gKO4zSVJjerQQ3wM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    business_name: str = raw_data.business_name
    gst_number: str = raw_data.gst_number
    fssai_number: str = raw_data.fssai_number
    phone: str = raw_data.phone
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "phone": phone,
        "user_id": user_id,
        "gst_number": gst_number,
        "is_verified": is_verified,
        "fssai_number": fssai_number,
        "business_name": business_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    business_name: str = raw_data.business_name
    gst_number: str = raw_data.gst_number
    fssai_number: str = raw_data.fssai_number
    phone: str = raw_data.phone
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "phone": phone,
            "user_id": user_id,
            "gst_number": gst_number,
            "is_verified": is_verified,
            "fssai_number": fssai_number,
            "business_name": business_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def delete_catalog_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogProducts)
    query = query.filter(and_(models.CatalogProducts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        catalog_products_deleted = record_to_delete.to_dict()
    else:
        catalog_products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_deleted": catalog_products_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJya3JhdmkxMTEyODFAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiOWQwZmY2YmY1YmI0NGY3YWEyODFjYzM0Yzg5ZDUzMGYiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiUmF2aUt1bWFyIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgzMzQxMDQwLCAiZXhwaXJ5X3RpbWUiOiAxNzgzMzQxMDQwfYwdTcbs0MQs0go1Lm2B2muftw2kGQ2KTc5PF7SnLgAhSTVw1U-joZoLJbilcg-zp8ktzMGkUkxsDuapPTb7Awk",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_40b19f4d231a468eb1c6487450f50b53",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_catalog_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCatalogCategories,
):
    name: str = raw_data.name
    description: str = raw_data.description

    record_to_be_added = {"name": name, "description": description}
    new_catalog_categories = models.CatalogCategories(**record_to_be_added)
    db.add(new_catalog_categories)
    db.commit()
    db.refresh(new_catalog_categories)
    catalog_categories_inserted_record = new_catalog_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "catalog_categories_inserted_record": catalog_categories_inserted_record
        },
    }
    return res


async def put_catalog_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCatalogCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description

    query = db.query(models.CatalogCategories)
    query = query.filter(and_(models.CatalogCategories.id == id))
    catalog_categories_edited_record = query.first()

    if catalog_categories_edited_record:
        for key, value in {"id": id, "name": name, "description": description}.items():
            setattr(catalog_categories_edited_record, key, value)

        db.commit()

        db.refresh(catalog_categories_edited_record)

        catalog_categories_edited_record = (
            catalog_categories_edited_record.to_dict()
            if hasattr(catalog_categories_edited_record, "to_dict")
            else vars(catalog_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_categories_edited_record": catalog_categories_edited_record},
    }
    return res


async def delete_catalog_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogCategories)
    query = query.filter(and_(models.CatalogCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        catalog_categories_deleted = record_to_delete.to_dict()
    else:
        catalog_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_categories_deleted": catalog_categories_deleted},
    }
    return res


async def delete_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_addresses_deleted = record_to_delete.to_dict()
    else:
        user_addresses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_deleted": user_addresses_deleted},
    }
    return res


async def put_sales_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSalesOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    total_price: float = raw_data.total_price

    query = db.query(models.SalesOrderItems)
    query = query.filter(and_(models.SalesOrderItems.id == id))
    sales_order_items_edited_record = query.first()

    if sales_order_items_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "quantity": quantity,
            "product_id": product_id,
            "unit_price": unit_price,
            "total_price": total_price,
        }.items():
            setattr(sales_order_items_edited_record, key, value)

        db.commit()

        db.refresh(sales_order_items_edited_record)

        sales_order_items_edited_record = (
            sales_order_items_edited_record.to_dict()
            if hasattr(sales_order_items_edited_record, "to_dict")
            else vars(sales_order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_order_items_edited_record": sales_order_items_edited_record},
    }
    return res


async def delete_sales_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SalesOrderItems)
    query = query.filter(and_(models.SalesOrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sales_order_items_deleted = record_to_delete.to_dict()
    else:
        sales_order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_order_items_deleted": sales_order_items_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """A2GNOmTyuZwa35W1U3Sij-OsVG8gKO4zSVJjerQQ3wM=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """A2GNOmTyuZwa35W1U3Sij-OsVG8gKO4zSVJjerQQ3wM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res
