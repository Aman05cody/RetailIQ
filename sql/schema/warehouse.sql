-- Dedicated schema. Loader replaces only these eight known tables, in one transaction.
CREATE SCHEMA IF NOT EXISTS retailiq;
SET LOCAL search_path TO retailiq, public;

CREATE TABLE dim_date (
    date_key integer PRIMARY KEY,
    calendar_date date NOT NULL UNIQUE,
    year smallint NOT NULL, quarter smallint NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month smallint NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_start date NOT NULL, year_month text NOT NULL,
    is_complete_purchase_month boolean NOT NULL
);
CREATE TABLE dim_customer (
    customer_id text PRIMARY KEY,
    customer_unique_id text NOT NULL,
    customer_zip_code_prefix text NOT NULL CHECK (customer_zip_code_prefix ~ '^[0-9]{5}$'),
    customer_city text NOT NULL, customer_state text NOT NULL
);
CREATE TABLE dim_product (
    product_id text PRIMARY KEY,
    product_category_name text,
    category_name text NOT NULL,
    product_name_length numeric CHECK(product_name_length>=0),
    product_description_length numeric CHECK(product_description_length>=0),
    product_photos_qty numeric CHECK(product_photos_qty>=0),
    product_weight_g numeric CHECK(product_weight_g>=0),
    product_length_cm numeric CHECK(product_length_cm>=0),
    product_height_cm numeric CHECK(product_height_cm>=0),
    product_width_cm numeric CHECK(product_width_cm>=0)
);
CREATE TABLE dim_seller (
    seller_id text PRIMARY KEY,
    seller_zip_code_prefix text NOT NULL CHECK (seller_zip_code_prefix ~ '^[0-9]{5}$'),
    seller_city text NOT NULL, seller_state text NOT NULL
);
CREATE TABLE fact_order (
    order_id text PRIMARY KEY,
    customer_id text NOT NULL REFERENCES dim_customer,
    order_status text NOT NULL CHECK (order_status IN ('delivered','shipped','canceled','unavailable','invoiced','processing','created','approved')),
    order_purchase_timestamp timestamp NOT NULL,
    order_approved_at timestamp,
    order_delivered_carrier_date timestamp,
    order_delivered_customer_date timestamp,
    order_estimated_delivery_date timestamp,
    purchase_date_key integer NOT NULL REFERENCES dim_date,
    delivered_date_key integer REFERENCES dim_date,
    estimated_date_key integer REFERENCES dim_date,
    is_delivered boolean NOT NULL CHECK (is_delivered = (order_status='delivered')),
    item_count bigint NOT NULL CHECK (item_count>=0),
    merchandise_cents bigint CHECK (merchandise_cents>=0),
    freight_cents bigint CHECK (freight_cents>=0),
    payment_count bigint NOT NULL CHECK (payment_count>=0),
    payment_cents bigint CHECK (payment_cents>=0),
    representative_review_row_id bigint,
    review_score smallint CHECK (review_score BETWEEN 1 AND 5),
    delivery_days double precision CHECK (delivery_days>=0),
    on_time boolean,
    UNIQUE(order_id,customer_id,purchase_date_key,order_status,is_delivered),
    CHECK ((item_count=0)=(merchandise_cents IS NULL)),
    CHECK ((item_count=0)=(freight_cents IS NULL)),
    CHECK ((payment_count=0)=(payment_cents IS NULL)),
    CHECK ((representative_review_row_id IS NULL)=(review_score IS NULL))
);
CREATE TABLE fact_item (
    order_id text NOT NULL,
    order_item_id integer NOT NULL CHECK (order_item_id>0),
    product_id text NOT NULL REFERENCES dim_product,
    seller_id text NOT NULL REFERENCES dim_seller,
    shipping_limit_date timestamp,
    price_cents bigint NOT NULL CHECK (price_cents>=0),
    freight_value_cents bigint NOT NULL CHECK (freight_value_cents>=0),
    customer_id text NOT NULL REFERENCES dim_customer,
    purchase_date_key integer NOT NULL REFERENCES dim_date,
    order_status text NOT NULL,
    is_delivered boolean NOT NULL,
    PRIMARY KEY(order_id,order_item_id),
    FOREIGN KEY(order_id,customer_id,purchase_date_key,order_status,is_delivered)
      REFERENCES fact_order(order_id,customer_id,purchase_date_key,order_status,is_delivered)
);
CREATE TABLE fact_payment (
    order_id text NOT NULL,
    payment_sequential integer NOT NULL CHECK (payment_sequential>0),
    payment_type text NOT NULL,
    payment_installments integer NOT NULL CHECK (payment_installments>=0),
    payment_value_cents bigint NOT NULL CHECK (payment_value_cents>=0),
    customer_id text NOT NULL REFERENCES dim_customer,
    purchase_date_key integer NOT NULL REFERENCES dim_date,
    order_status text NOT NULL,
    is_delivered boolean NOT NULL,
    PRIMARY KEY(order_id,payment_sequential),
    FOREIGN KEY(order_id,customer_id,purchase_date_key,order_status,is_delivered)
      REFERENCES fact_order(order_id,customer_id,purchase_date_key,order_status,is_delivered)
);
CREATE TABLE fact_review (
    review_row_id bigint PRIMARY KEY, review_id text NOT NULL,
    order_id text NOT NULL, review_score smallint NOT NULL CHECK (review_score BETWEEN 1 AND 5),
    review_creation_date timestamp, review_answer_timestamp timestamp,
    customer_id text NOT NULL REFERENCES dim_customer,
    purchase_date_key integer NOT NULL REFERENCES dim_date,
    order_status text NOT NULL, is_delivered boolean NOT NULL,
    UNIQUE(order_id,review_row_id,review_score),
    FOREIGN KEY(order_id,customer_id,purchase_date_key,order_status,is_delivered)
      REFERENCES fact_order(order_id,customer_id,purchase_date_key,order_status,is_delivered)
);
ALTER TABLE fact_order ADD CONSTRAINT representative_review_fk
    FOREIGN KEY(order_id,representative_review_row_id,review_score)
    REFERENCES fact_review(order_id,review_row_id,review_score) DEFERRABLE INITIALLY DEFERRED;
CREATE INDEX ON dim_customer(customer_unique_id);
CREATE INDEX ON dim_customer(customer_state);
CREATE INDEX ON dim_product(category_name);
CREATE INDEX ON fact_order(purchase_date_key);
CREATE INDEX ON fact_order(customer_id);
CREATE INDEX ON fact_order(order_status);
CREATE INDEX ON fact_item(product_id);
CREATE INDEX ON fact_item(seller_id);
CREATE INDEX ON fact_item(purchase_date_key);
CREATE INDEX ON fact_payment(payment_type);
CREATE INDEX ON fact_payment(purchase_date_key);
CREATE INDEX ON fact_review(order_id);
