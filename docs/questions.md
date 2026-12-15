Folder	                             Fields
customers	    customer_id, name, city, signup_date
restaurants	    restaurant_id, name, cuisine, city
orders	        order_id, customer_id, restaurant_id, amount, status, order_time
deliveries	    order_id, picked_time, delivered_time
reviews	        order_id, rating, review_text


Q.No	Business question	                                           Gold table
Q1	Daily revenue and order count per restaurant city	     gold_daily_revenue_city
Q2	Top 10 restaurants by revenue each week	                 gold_top_restaurants_weekly
Q3	Average delivery time per city	                         gold_delivery_time_city
Q4	Cancelled order percentage	                             gold_cancelled_percentage
Q5	Restaurants with the most late deliveries	             gold_late_restaurants
Q6	Repeat customers with more than 5 orders	             gold_top_customers
Q7	Average rating per cuisine	                             gold_rating_cuisine
Q8	Revenue by customer city vs restaurant city	             gold_revenue_city_comparison