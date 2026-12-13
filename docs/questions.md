Folder	                             Fields
customers	    customer_id, name, city, signup_date
restaurants	    restaurant_id, name, cuisine, city
orders	        order_id, customer_id, restaurant_id, amount, status, order_time
deliveries	    order_id, picked_time, delivered_time
reviews	        order_id, rating, review_text



Daily revenue and number of orders per restaurant city?
orders, restaurants

Top 10 restaurants by revenue each week?
orders, restaurants


Average delivery time per city?
deliveries, orders, restaurant


What percentage of orders are cancelled?
orders


Which restaurants have the most late deliveries (over 60 minutes)?
deliveries, orders, restaurant

Repeat customers: who ordered more than 5 times?
orders, customers


Average rating per cuisine?
reviews, orders, restaurants


Revenue by customer city vs restaurant city?
orders, restaurant, customers

