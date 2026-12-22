"""Canonical model, columns, relationships and measures used by generator and checks."""
# type codes: text, int, date, datetime, decimal, bool. Date is represented as dateTime in TMSL.
TABLES={
"dim_date":{"date_key":"int","calendar_date":"date","year":"int","quarter":"int","month":"int","month_start":"date","year_month":"text","is_complete_purchase_month":"bool","is_comparable_month":"bool","year_month_sort":"int","month_label":"text"},
"dim_customer":{"customer_id":"text","customer_unique_id":"text","customer_zip_code_prefix":"text","customer_city":"text","customer_state":"text"},
"dim_product":{"product_id":"text","product_category_name":"text","category_name":"text","product_name_length":"int","product_description_length":"int","product_photos_qty":"int","product_weight_g":"decimal","product_length_cm":"decimal","product_height_cm":"decimal","product_width_cm":"decimal"},
"dim_seller":{"seller_id":"text","seller_zip_code_prefix":"text","seller_city":"text","seller_state":"text"},
"fact_order":{"order_id":"text","customer_id":"text","order_status":"text","order_purchase_timestamp":"datetime","order_approved_at":"datetime","order_delivered_carrier_date":"datetime","order_delivered_customer_date":"datetime","order_estimated_delivery_date":"datetime","purchase_date_key":"int","delivered_date_key":"int","estimated_date_key":"int","is_delivered":"bool","item_count":"int","merchandise_cents":"int","freight_cents":"int","payment_count":"int","payment_cents":"int","representative_review_row_id":"int","review_score":"int","delivery_days":"decimal","on_time":"bool","customer_unique_id":"text","delivery_group":"text","is_first_purchase":"bool"},
"fact_item":{"order_id":"text","order_item_id":"int","product_id":"text","seller_id":"text","shipping_limit_date":"datetime","price_cents":"int","freight_value_cents":"int","customer_id":"text","purchase_date_key":"int","order_status":"text","is_delivered":"bool"},
"fact_payment":{"order_id":"text","payment_sequential":"int","payment_type":"text","payment_installments":"int","payment_value_cents":"int","customer_id":"text","purchase_date_key":"int","order_status":"text","is_delivered":"bool"},
"fact_review":{"review_row_id":"int","review_id":"text","order_id":"text","review_score":"int","review_creation_date":"datetime","review_answer_timestamp":"datetime","customer_id":"text","purchase_date_key":"int","order_status":"text","is_delivered":"bool"},
"rfm_snapshot":{"customer_unique_id":"text","as_of_date":"date","recency_days":"int","frequency":"int","monetary_cents":"int","r_score":"int","f_score":"int","m_score":"int","segment":"text"},
"cohort_retention":{"first_month":"date","offset_month":"int","activity_month":"date","cohort_size":"int","complete_cohort":"bool","observed":"bool","comparable_activity_month":"bool","active_customers":"int","retention_rate":"decimal"},
}
RELATIONSHIPS=[]
for t in ("fact_order","fact_item","fact_payment","fact_review"):
    RELATIONSHIPS += [(t,"purchase_date_key","dim_date","date_key",True),(t,"customer_id","dim_customer","customer_id",True)]
RELATIONSHIPS += [("fact_item","product_id","dim_product","product_id",True),("fact_item","seller_id","dim_seller","seller_id",True),
("fact_order","delivered_date_key","dim_date","date_key",False),("fact_order","estimated_date_key","dim_date","date_key",False)]
FMT_INT="#,0"; FMT_BRL='"R$" #,0.00'; FMT_PCT="0.00%"; FMT_DEC="0.00"
MEASURES=[]
def add(name,folder,expr,fmt=FMT_INT,description="",table="fact_order"):
    MEASURES.append(dict(name=name,displayFolder=folder,expression=expr,formatString=fmt,description=description,table=table))
def order(name,expr,fmt=FMT_INT,desc=""):add(name,"01 Executive",expr,fmt,desc)
order("Placed Orders","COUNTROWS('fact_order')",desc="All order statuses at purchase date.")
order("Delivered Orders","CALCULATE([Placed Orders], KEEPFILTERS('fact_order'[is_delivered] = TRUE()))")
order("Canceled Orders","CALCULATE([Placed Orders], KEEPFILTERS('fact_order'[order_status] = \"canceled\"))")
order("Unavailable Orders","CALCULATE([Placed Orders], KEEPFILTERS('fact_order'[order_status] = \"unavailable\"))")
order("Delivered Order Share","DIVIDE([Delivered Orders], [Placed Orders])",FMT_PCT)
order("Cancellation Rate","DIVIDE([Canceled Orders], [Placed Orders])",FMT_PCT)
order("Merchandise Sales","DIVIDE(CALCULATE(SUM('fact_order'[merchandise_cents]), KEEPFILTERS('fact_order'[is_delivered] = TRUE())),100)",FMT_BRL,"Gross item price for delivered orders, not accounting revenue or profit. Not product-filterable.")
order("Freight Charged","DIVIDE(CALCULATE(SUM('fact_order'[freight_cents]), KEEPFILTERS('fact_order'[is_delivered] = TRUE())),100)",FMT_BRL)
order("Customer Payments","DIVIDE(CALCULATE(SUM('fact_order'[payment_cents]), KEEPFILTERS('fact_order'[is_delivered] = TRUE())),100)",FMT_BRL)
order("AOV Eligible Orders","CALCULATE(COUNT('fact_order'[merchandise_cents]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))")
order("Average Order Value","DIVIDE([Merchandise Sales], [AOV Eligible Orders])",FMT_BRL)
add("Purchasing Customers","03 Customers","CALCULATE(DISTINCTCOUNT('fact_order'[customer_unique_id]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))")
add("Repeat Customers","03 Customers","COUNTROWS(FILTER(VALUES('fact_order'[customer_unique_id]), CALCULATE([Delivered Orders]) >= 2))")
add("Repeat Purchase Rate","03 Customers","DIVIDE([Repeat Customers], [Purchasing Customers])",FMT_PCT,"Within selected purchase-date window; not cohort retention.")
add("New Customers","03 Customers","CALCULATE(DISTINCTCOUNT('fact_order'[customer_unique_id]), KEEPFILTERS('fact_order'[is_first_purchase] = TRUE()))",description="First observed delivered purchase timestamp, not first-ever.")
# Time intelligence restricted to a whole calendar month in the screened historical window.
month_valid="""VAR m = SELECTEDVALUE('dim_date'[month_start])
VAR wholeMonth = NOT ISBLANK(m) && COUNTROWS(VALUES('dim_date'[calendar_date])) = DAY(EOMONTH(m,0))
VAR screened = m >= DATE(2017,1,1) && m <= DATE(2018,8,1)
"""
for name,lag in [("Merchandise MoM Growth",1),("Merchandise YoY Growth",12)]:
    add(name,"02 Trends",month_valid+f"""VAR priorMonth = EDATE(m,-{lag})
VAR prior = CALCULATE([Merchandise Sales], REMOVEFILTERS('dim_date'), 'dim_date'[month_start] = priorMonth)
RETURN IF(wholeMonth && screened && priorMonth >= DATE(2017,1,1), DIVIDE([Merchandise Sales]-prior,prior))""",FMT_PCT,"Blank unless both full months are comparable.")
add("Merchandise 3M Moving Average","02 Trends",month_valid+"""VAR startMonth = EDATE(m,-2)
VAR total = CALCULATE([Merchandise Sales], REMOVEFILTERS('dim_date'), 'dim_date'[month_start] >= startMonth, 'dim_date'[month_start] <= m)
RETURN IF(wholeMonth && screened && startMonth >= DATE(2017,1,1), DIVIDE(COALESCE(total,0),3))""",FMT_BRL)
add("Merchandise Annual YoY Growth","02 Trends","""VAR y = SELECTEDVALUE('dim_date'[year])
VAR fullCurrent = CALCULATE(DISTINCTCOUNT('dim_date'[month_start]), REMOVEFILTERS('dim_date'), 'dim_date'[year] = y, 'dim_date'[is_comparable_month] = TRUE())
VAR fullPrior = CALCULATE(DISTINCTCOUNT('dim_date'[month_start]), REMOVEFILTERS('dim_date'), 'dim_date'[year] = y-1, 'dim_date'[is_comparable_month] = TRUE())
VAR prior = CALCULATE([Merchandise Sales], REMOVEFILTERS('dim_date'), 'dim_date'[year] = y-1)
RETURN IF(NOT ISBLANK(y) && fullCurrent = 12 && fullPrior = 12 && COUNTROWS(VALUES('dim_date'[calendar_date])) = DATEDIFF(DATE(y,1,1),DATE(y+1,1,1),DAY), DIVIDE([Merchandise Sales]-prior,prior))""",FMT_PCT,"Blank for this historical dataset because no consecutive comparable full years.")
for name,expr,fmt in [
("On Time Eligible Orders","CALCULATE(COUNTROWS('fact_order'), KEEPFILTERS('fact_order'[is_delivered] = TRUE()), KEEPFILTERS(NOT ISBLANK('fact_order'[on_time])))",FMT_INT),
("On Time Orders","CALCULATE([Delivered Orders], KEEPFILTERS('fact_order'[on_time] = TRUE()))",FMT_INT),
("Late Orders","CALCULATE([Delivered Orders], KEEPFILTERS('fact_order'[on_time] == FALSE()))",FMT_INT),
("On Time Delivery Rate","DIVIDE([On Time Orders], [On Time Eligible Orders])",FMT_PCT),
("Delivery Duration Eligible Orders","CALCULATE(COUNT('fact_order'[delivery_days]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))",FMT_INT),
("Average Delivery Days","CALCULATE(AVERAGE('fact_order'[delivery_days]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))",FMT_DEC),
("Reviewed Orders","CALCULATE(COUNT('fact_order'[review_score]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))",FMT_INT),
("Average Review Score","CALCULATE(AVERAGE('fact_order'[review_score]), KEEPFILTERS('fact_order'[is_delivered] = TRUE()))",FMT_DEC),
("Low Review Orders","CALCULATE([Reviewed Orders], KEEPFILTERS('fact_order'[review_score] IN {1,2}))",FMT_INT),
("Low Review Rate","DIVIDE([Low Review Orders], [Reviewed Orders])",FMT_PCT),
("Delivered Orders by Delivery Date","CALCULATE([Delivered Orders], USERELATIONSHIP('fact_order'[delivered_date_key], 'dim_date'[date_key]))",FMT_INT)
]:add(name,"04 Logistics",expr,fmt)
def item(name,expr,fmt=FMT_INT,desc=""):add(name,"05 Product",expr,fmt,desc,"fact_item")
item("Delivered Items","CALCULATE(COUNTROWS('fact_item'), KEEPFILTERS('fact_item'[is_delivered] = TRUE()))")
item("Item Merchandise Sales","DIVIDE(CALCULATE(SUM('fact_item'[price_cents]), KEEPFILTERS('fact_item'[is_delivered] = TRUE())),100)",FMT_BRL,"Use with product/category/seller filters.")
item("Item Freight Charged","DIVIDE(CALCULATE(SUM('fact_item'[freight_value_cents]), KEEPFILTERS('fact_item'[is_delivered] = TRUE())),100)",FMT_BRL)
item("Item Distinct Orders","CALCULATE(DISTINCTCOUNT('fact_item'[order_id]), KEEPFILTERS('fact_item'[is_delivered] = TRUE()))")
item("Category Share","DIVIDE([Item Merchandise Sales], CALCULATE([Item Merchandise Sales], ALLSELECTED('dim_product'[category_name])))",FMT_PCT)
item("Category Rank","IF(ISINSCOPE('dim_product'[category_name]), RANKX(ALLSELECTED('dim_product'[category_name]), [Item Merchandise Sales],,DESC,Dense))")
item("Category Cumulative Share","""VAR currentValue = [Item Merchandise Sales]
VAR selectedCategories = ALLSELECTED('dim_product'[category_name])
VAR accumulated = SUMX(FILTER(selectedCategories, CALCULATE([Item Merchandise Sales]) >= currentValue), CALCULATE([Item Merchandise Sales]))
VAR total = CALCULATE([Item Merchandise Sales], selectedCategories)
RETURN IF(ISINSCOPE('dim_product'[category_name]), DIVIDE(accumulated,total))""",FMT_PCT,"Dense tie grouping. Categories have no ties in reference full-scope output.")
def payment(name,expr,fmt=FMT_INT):add(name,"06 Tender",expr,fmt,table="fact_payment")
payment("Delivered Payment Rows","CALCULATE(COUNTROWS('fact_payment'), KEEPFILTERS('fact_payment'[is_delivered] = TRUE()))")
payment("Tender Value","DIVIDE(CALCULATE(SUM('fact_payment'[payment_value_cents]), KEEPFILTERS('fact_payment'[is_delivered] = TRUE())),100)",FMT_BRL)
payment("Orders Using Method","CALCULATE(DISTINCTCOUNT('fact_payment'[order_id]), KEEPFILTERS('fact_payment'[is_delivered] = TRUE()))")
payment("Payment Method Share","DIVIDE([Tender Value], CALCULATE([Tender Value], ALLSELECTED('fact_payment'[payment_type])))",FMT_PCT)
for n,e,f in [("RFM Customers","COUNTROWS('rfm_snapshot')",FMT_INT),("RFM Delivered Orders","SUM('rfm_snapshot'[frequency])",FMT_INT),
              ("RFM Merchandise","DIVIDE(SUM('rfm_snapshot'[monetary_cents]),100)",FMT_BRL),("RFM Mean Recency","AVERAGE('rfm_snapshot'[recency_days])",FMT_DEC)]:
    add(n,"07 RFM snapshot",e,f,"Fixed 2018-09-01 snapshot. Disconnected from transactional date/region filters.","rfm_snapshot")
for n,col in [("Cohort Eligible Customers","cohort_size"),("Cohort Active Customers","active_customers")]:
    add(n,"08 Cohort retention",f"""IF(HASONEVALUE('cohort_retention'[offset_month]), CALCULATE(SUM('cohort_retention'[{col}]), KEEPFILTERS('cohort_retention'[complete_cohort] = TRUE()), KEEPFILTERS('cohort_retention'[observed] = TRUE()), KEEPFILTERS('cohort_retention'[comparable_activity_month] = TRUE())))""",FMT_INT,"Single offset only; weighted over comparable observed cohorts.","cohort_retention")
add("Cohort Retention Rate","08 Cohort retention","DIVIDE([Cohort Active Customers], [Cohort Eligible Customers])",FMT_PCT,"Blank if unavailable or multiple offsets; zero is observed zero.","cohort_retention")
add("Review Observations","09 Review detail","CALCULATE(COUNTROWS('fact_review'), KEEPFILTERS('fact_review'[is_delivered] = TRUE()))",table="fact_review")
