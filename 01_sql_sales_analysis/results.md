# Query results

## 1. Headline KPIs (delivered orders only)

```
 orders  customers  revenue  avg_order_value
   5215       1123 38925998           7464.0
```

## 2. Monthly revenue and month-on-month growth

```
  month  revenue  mom_growth_pct
2025-01  1222484             NaN
2025-02   956207           -21.8
2025-03   753159           -21.2
2025-04  1363690            81.1
2025-05  1307919            -4.1
2025-06  1361319             4.1
2025-07  1407036             3.4
2025-08  1100132           -21.8
2025-09  1498767            36.2
2025-10  2640568            76.2
2025-11  2586691            -2.0
2025-12  1664335           -35.7
2026-01  1116086           -32.9
2026-02  1565775            40.3
2026-03  1681558             7.4
2026-04  1669910            -0.7
2026-05  2151117            28.8
2026-06  1514547           -29.6
2026-07  1515099             0.0
2026-08  1891683            24.9
2026-09  1528094           -19.2
2026-10  3296615           115.7
2026-11  3133207            -5.0
```

## 3. Revenue, profit and margin by category

```
      category  revenue  profit  margin_pct
   Electronics 25120397 2976574        11.8
Home & Kitchen  6786039 1918446        28.3
       Fashion  4865140 2142367        44.0
        Beauty  1623167  853686        52.6
         Books   531255  114005        21.5
```

## 4. Top 3 products by profit within each category

```
      category  rnk          product_name  profit
        Beauty    1         Beauty Item 7  180320
        Beauty    2         Beauty Item 5  169182
        Beauty    3         Beauty Item 8  164274
         Books    1          Books Item 8   23643
         Books    2          Books Item 7   22575
         Books    3          Books Item 1   16644
   Electronics    1    Electronics Item 1  539752
   Electronics    2    Electronics Item 7  502632
   Electronics    3    Electronics Item 8  484344
       Fashion    1        Fashion Item 4  614250
       Fashion    2        Fashion Item 5  402000
       Fashion    3        Fashion Item 6  267854
Home & Kitchen    1 Home & Kitchen Item 4  386937
Home & Kitchen    2 Home & Kitchen Item 3  363910
Home & Kitchen    3 Home & Kitchen Item 5  324009
```

## 5. Revenue by state

```
        state  orders  revenue
  Maharashtra    1293 10179598
        Delhi     961  7097911
Uttar Pradesh     669  5101910
    Karnataka     667  4575333
   Tamil Nadu     493  3583589
  West Bengal     439  3099420
    Telangana     412  2918851
    Rajasthan     281  2369386
```

## 6. Cancellation and return rate by payment method

```
  payment_method  orders  cancel_pct  return_pct
Cash on Delivery    1643        11.5        12.2
     Net Banking     426         3.5         5.9
             UPI    2618         3.4         6.2
            Card    1313         2.3         5.6
```

## 7. One-time vs repeat customers

```
customer_type  customers  revenue_share_pct
     One-time        280                5.4
       Repeat        843               94.6
```

## 8. RFM customer segments

```
               segment  customers  revenue
             Champions        348 24929928
At risk (was frequent)        153  6909160
               Dormant        409  4103009
 Recent, low frequency        153  2078548
                Others         60   905353
```
