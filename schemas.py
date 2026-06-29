from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BillingInvoices(BaseModel):
    order_id: Optional[Union[int, float]]=None
    invoice_number: str
    buyer_details: Optional[str]=None
    seller_details: Optional[str]=None
    line_items: Optional[str]=None
    subtotal_amount: float
    gst_amount: float
    total_amount: float
    pdf_url: Optional[str]=None
    issued_at_dt: Optional[Any]=None


class ReadBillingInvoices(BaseModel):
    order_id: Optional[Union[int, float]]=None
    invoice_number: str
    buyer_details: Optional[str]=None
    seller_details: Optional[str]=None
    line_items: Optional[str]=None
    subtotal_amount: float
    gst_amount: float
    total_amount: float
    pdf_url: Optional[str]=None
    issued_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CatalogCategories(BaseModel):
    name: str
    description: Optional[str]=None


class ReadCatalogCategories(BaseModel):
    name: str
    description: Optional[str]=None
    class Config:
        from_attributes = True


class CatalogProducts(BaseModel):
    seller_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    sku_code: Optional[str]=None
    unit_type: str
    stock_quantity: Optional[Union[int, float]]=None
    min_order_quantity: int
    pricing_tiers: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCatalogProducts(BaseModel):
    seller_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    sku_code: Optional[str]=None
    unit_type: str
    stock_quantity: Optional[Union[int, float]]=None
    min_order_quantity: int
    pricing_tiers: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NegotiationQuotes(BaseModel):
    buyer_id: Optional[Union[int, float]]=None
    seller_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    requested_quantity: int
    target_price: float
    status: str
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadNegotiationQuotes(BaseModel):
    buyer_id: Optional[Union[int, float]]=None
    seller_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    requested_quantity: int
    target_price: float
    status: str
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductReviews(BaseModel):
    product_id: Optional[Union[int, float]]=None
    buyer_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProductReviews(BaseModel):
    product_id: Optional[Union[int, float]]=None
    buyer_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SalesOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    unit_price: float
    total_price: float


class ReadSalesOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    unit_price: float
    total_price: float
    class Config:
        from_attributes = True


class SalesOrders(BaseModel):
    buyer_id: Optional[Union[int, float]]=None
    address_id: Optional[Union[int, float]]=None
    status: str
    payment_status: str
    subtotal_amount: float
    gst_amount: float
    total_amount: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSalesOrders(BaseModel):
    buyer_id: Optional[Union[int, float]]=None
    address_id: Optional[Union[int, float]]=None
    status: str
    payment_status: str
    subtotal_amount: float
    gst_amount: float
    total_amount: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserAddresses(BaseModel):
    user_id: Optional[Union[int, float]]=None
    address_label: Optional[str]=None
    street_line1: str
    street_line2: Optional[str]=None
    city: str
    state: str
    postal_code: str
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserAddresses(BaseModel):
    user_id: Optional[Union[int, float]]=None
    address_label: Optional[str]=None
    street_line1: str
    street_line2: Optional[str]=None
    city: str
    state: str
    postal_code: str
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    role: str
    business_name: Optional[str]=None
    gst_number: Optional[str]=None
    fssai_number: Optional[str]=None
    phone: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    role: str
    business_name: Optional[str]=None
    gst_number: Optional[str]=None
    fssai_number: Optional[str]=None
    phone: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProductReviews(BaseModel):
    product_id: Optional[Union[int, float]]=None
    buyer_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Optional[Union[int, float]]=None
    buyer_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBillingInvoices(BaseModel):
    order_id: Optional[Union[int, float]]=None
    invoice_number: str = Field(..., max_length=100)
    buyer_details: Optional[str]=None
    seller_details: Optional[str]=None
    line_items: Optional[str]=None
    subtotal_amount: Any = Field(...)
    gst_amount: Any = Field(...)
    total_amount: Any = Field(...)
    pdf_url: Optional[str]=None
    issued_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSalesOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    total_price: Any = Field(...)

    class Config:
        from_attributes = True



class PostNegotiationQuotes(BaseModel):
    buyer_id: Optional[Union[int, float]]=None
    seller_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    requested_quantity: Union[int, float] = Field(...)
    target_price: Any = Field(...)
    status: str = Field(..., max_length=50)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNegotiationQuotesId(BaseModel):
    id: str = Field(..., max_length=100)
    buyer_id: Optional[Union[int, float]]=None
    seller_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    requested_quantity: Union[int, float] = Field(...)
    target_price: Any = Field(...)
    status: str = Field(..., max_length=50)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBillingInvoicesId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Optional[Union[int, float]]=None
    invoice_number: str = Field(..., max_length=100)
    buyer_details: Optional[str]=None
    seller_details: Optional[str]=None
    line_items: Optional[str]=None
    subtotal_amount: Any = Field(...)
    gst_amount: Any = Field(...)
    total_amount: Any = Field(...)
    pdf_url: Optional[str]=None
    issued_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCatalogProducts(BaseModel):
    seller_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    sku_code: Optional[str]=None
    unit_type: str = Field(..., max_length=20)
    stock_quantity: Optional[Union[int, float]]=None
    min_order_quantity: Union[int, float] = Field(...)
    pricing_tiers: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCatalogProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    seller_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    sku_code: Optional[str]=None
    unit_type: str = Field(..., max_length=20)
    stock_quantity: Optional[Union[int, float]]=None
    min_order_quantity: Union[int, float] = Field(...)
    pricing_tiers: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserAddresses(BaseModel):
    user_id: Optional[Union[int, float]]=None
    address_label: Optional[str]=None
    street_line1: str = Field(..., max_length=255)
    street_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    postal_code: str = Field(..., max_length=20)
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserAddressesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    address_label: Optional[str]=None
    street_line1: str = Field(..., max_length=255)
    street_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    postal_code: str = Field(..., max_length=20)
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSalesOrders(BaseModel):
    buyer_id: Optional[Union[int, float]]=None
    address_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=50)
    payment_status: str = Field(..., max_length=50)
    subtotal_amount: Any = Field(...)
    gst_amount: Any = Field(...)
    total_amount: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSalesOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    buyer_id: Optional[Union[int, float]]=None
    address_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=50)
    payment_status: str = Field(..., max_length=50)
    subtotal_amount: Any = Field(...)
    gst_amount: Any = Field(...)
    total_amount: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    role: str = Field(..., max_length=20)
    business_name: Optional[str]=None
    gst_number: Optional[str]=None
    fssai_number: Optional[str]=None
    phone: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    role: str = Field(..., max_length=20)
    business_name: Optional[str]=None
    gst_number: Optional[str]=None
    fssai_number: Optional[str]=None
    phone: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCatalogCategories(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None

    class Config:
        from_attributes = True



class PutCatalogCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None

    class Config:
        from_attributes = True



class PutSalesOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    total_price: Any = Field(...)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProductReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBillingInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for get_billing_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSalesOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_sales_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCatalogCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_catalog_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNegotiationQuotesIdQueryParams(BaseModel):
    """Query parameter validation for get_negotiation_quotes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBillingInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_billing_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCatalogProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_catalog_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNegotiationQuotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_negotiation_quotes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSalesOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_sales_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSalesOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_sales_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCatalogProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_catalog_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCatalogCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_catalog_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSalesOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sales_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
