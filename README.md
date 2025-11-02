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
NOT COMPLETE  
Figure 1: Control Flow Graph between major elements of our program. Legend: [insert legend]
![CFG_CMPUT291_MiniProj1](https://github.com/user-attachments/assets/37a3d609-f87b-4271-954e-7c3686b953fa)


## 3. **Testing Strategy**  
      We tested every branch of our control flow graph to ensure our program behaved as expected. This dealt with most input/output testing.
   we also tested our queries by inserting edge cases into our database.
   | Test Case | Description | Expected Output | Actual Output |
   |---|---|---:|---|
   | Search Products paganation  |  Created 7 different laptops | page of 5 laptops, when entering 'n' for next page of 2 more laptops | page of 5 laptops, when entering 'n' for next page of 2 more laptops  |
   | Search Products searching keywords | Searched "Laptop High" and "High Laptop" | 5 entries for laptops for both entries | Only received 5 entries for first keyword search |
   | Search Products increment product in cart  |  Testing to see if I can increment product of customer | Incremented until I reached max stock count, cannot incremenet anymore | Incremented until I reached max stock count, cannot incremenet anymore  |


## 4. **Team Work & Coordination**
   - Breakdown of work by member (tasks, estimates, progress).

   | Member (ccid) | Tasks/Areas | Est. Time | Progress / Notes |
   |---|---|---:|---|
   | eakimak | Startup + login/signup | 3 hours | Working |
   | eakimak | Cart Management | 4 hours | Working |
   | epkinch | Sales interface | 1 hour | Working |
   | epkinch | Weekly Sales Report |  2 hours | Working, formatting is questionable |
   | epkinch | View Past Orders | 2.5 hours | Working, formatting is questionable |
   | epkinch | Made cfg and tested branches | 4 hours | one function is still not implemented, and closing connections |
   | ebacsa | prj_values.sql | 1 hour | tested |
   | ebacsa | Customer UI | 2 hours | working/tested |
   | ebacsa | Customer Search Products | 5 hours | Working/tested |
   | ebacsa | View & Update products | 2 hours | Working/tested |
   | ebacsa | CLI arguement database | 20 mins | Working |

---

## Collaboration
List the names of anyone you collaborated with (as permitted by course policy), **or** state that you did not collaborate with anyone else.
