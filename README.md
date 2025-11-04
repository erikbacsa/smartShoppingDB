[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/Or0lo4Ny)

# CMPUT 291 Project 1 – Fall 2025

## Group Members
- **ebacsa**, Erik Bacsa  
- **epkinch**, Ethan Kinch  
- **eakimak**, Emily Kimak

---
# 1. **System Overview & User Guide**

## Getting Started
1. **Launch** the app.
2. Choose **Login** (enter *User ID* & *Password*) or **Signup** (enter *Name*, *Email*, *Password*).
3. On success, you land on your role’s home menu. If role is a customer, a session starts

## Customer

**1) Search Products**
- Enter any **keyword**; matches product **name** or **description** *(case-insensitive)*.
- Each search is recorded in **'search'** with **timestamp** and **session number**.
- Results show **5 per page** with **Next/Prev**.
- Selecting a product:
  - Shows full details and records a view in **'viewedProduct'**.
  - You can **Add to Cart** *(initial quantity = 1)* if stock is available.

**2) Cart & Checkout**
In **Cart**, you can:
- **Change quantity** *(must not exceed 'stock_count')*  
- **Remove** items  
- **Proceed to Checkout**

**Checkout flow**
1. Enter **shipping address**.
2. Review summary and **Confirm**.
3. On confirm:
   - Create **'orders'** *(unique order number, timestamp, 'sessionNo', shipping address)*.
   - Insert **'orderlines'** using **cart quantities** and **current product prices**.
   - **Decrement** product stock; **empty the cart**.

**3) My Orders**
- Shows past orders **newest first**, **5 per page** with **Next/Prev**.
- Each summary shows: **Order #**, **Date**, **Shipping Address**, **Total**.
- Selecting an order displays:
  - **Header:** Order #, Date, Shipping Address  
  - **Lines:** Product Name, Category, Quantity, Unit Price, Line Total  
  - **Footer:** **Grand Total**

## Sales

**1) Check & Update Products**
- Enter a **Product ID** to view details.
- Update **'price'** or **'stock_count'**; changes persist to **'products'**.

**2) Weekly Sales Report (last 7 days)**
Displays:
- **# distinct orders**
- **# distinct products sold**
- **# distinct purchasing customers**
- **Average amount per customer**
- **Total sales amount**

**3) Top-Selling Products**
- **Top 3 by distinct orders** *(count of unique orders per product)*.
- **Top 3 by views** from **'viewedProduct'**.

<img width="951" height="981" alt="291Proj1 drawio" src="https://github.com/user-attachments/assets/ba755edd-3d6b-4f3c-9ba6-5d666b40c253" />

---

## 2. **Detailed Software Design**  
Figure 1: Control Flow Graph between major elements of our program.
![CFG_CMPUT291_MiniProj1 (1)](https://github.com/user-attachments/assets/c60122d9-c951-4698-88dc-f905cd090c08)

Figure 2: Program components. Please see Fig.2 to further elucidate the relationships between components. 
| Component (Label on CFG) | Responsibility |
   |---|---|
   | main (main) | Entry point to our program. Performs some basic error handling and connects to the provided database. |
   | startup (startup) | Home page of our CLI. Allows user to log in or sign up. |
   | login (log in) | Asks user for id and password, if valid links them to the screen for their role. |
   | signup (sign up) | User can sign up for our program, once registered links them to customer screen. |
   | customerScreen (customer screen) | Interface for the customer role. |
   | searchProducts (search for products) | Allow for the customer to enter keywords to search the products table. Can add products to cart if a product is found. |
   | manage_cart_and_checkout (manage cart) | Customer can remove products, manage quantities, or proceed to checkout. |
   | view_past_orders (view past orders) | Customer can browse their past orders. |
   | salesScreen (sales screen) | Interface for the sales role. |
   | view_update_products_screen (view and update) | Products can have their price or stock count updated. |
   | weekly_sales_report (sales report) | Gives the user a sales report on the previous 7 days. |
   | top_selling_products (top selling) | Gives the user a report on the top three most ordered products. |
   | top_viewed_products (top viewed) | Gives the user a report on the top three most viewed products. |


## 3. **Testing Strategy**  
  We tested every branch of our control flow graph to ensure our program behaved as expected. This dealt with most input/output testing and  
  gave us context for branch coverage of our code. We also tested our queries by inserting edge cases into our database.
   | Test Case | Description | Expected Output | Actual Output |
   |---|---|---:|---|
   | Search Products paganation  |  Created 7 different laptops | page of 5 laptops, when entering 'n' for next page I get 2 laptops | page of 5 laptops, when entering 'n' for next page I get 2 laptops |
   | Search Products searching keywords | Searched "Laptop High" and "High Laptop" | 5 entries for laptops for both entries | Only received 5 entries for first keyword search |
   | Search Products increment product in cart  |  Testing to see if I can increment product of customer | Incremented until I reached max stock count, cannot incremenet anymore | Incremented until I reached max stock count, cannot incremenet anymore  |


## 4. **Team Work & Coordination**
   - Breakdown of work by member (tasks, estimates, progress).

   | Member (ccid) | Tasks/Areas | Est. Time | Progress / Notes |
   |---|---|---:|---|
   | eakimak | Startup + login/signup | 3 hours | Working |
   | eakimak | Removing item from cart | 1.5 hours | Working |
   | eakimak | Adjusting quantity of item in cart | 3 hours | Working |
   | eakimak | Checking out | 2 hours | Working |
   | epkinch | Sales interface | 1 hour | Working |
   | epkinch | Weekly Sales Report |  2 hours | Working, formatting is questionable |
   | epkinch | View Past Orders | 2.5 hours | Working, formatting is questionable |
   | epkinch | Made cfg and tested branches | 4 hours | one function is still not implemented, and closing connections |
   | epkinch | top viewed and sold reports | 30 minutes | Working |
   | epkinch | Software design table | 30 minutes | Done |
   | ebacsa | prj_values.sql | 1 hour | tested |
   | ebacsa | Customer UI | 2 hours | working/tested |
   | ebacsa | Customer Search Products | 6 hours | Working/tested |
   | ebacsa | View & Update products | 2 hours | Working/tested |
   | ebacsa | CLI arguement database | 20 mins | Working |
   | ebacsa | System Overview & Design | 1 hour | Completed |

---

## Collaboration
List the names of anyone you collaborated with (as permitted by course policy), **or** state that you did not collaborate with anyone else.
