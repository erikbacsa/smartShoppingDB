import sqlite3
import sys
import getpass
from searchProducts import *
from manageCart import *
import sys
from pathlib import Path

# IMPORTANT afterwards datebase is opened by args not hardcoded
def startup():
    print("Welcome! Please choose an option:\n1. Log in\n2. Sign up\n3. Quit")
    option = input()
    while(option not in ["1", "2", "3"]):
        print("Not a valid input. Please enter '1' to log in, '2' to sign up, or '3' to quit.")
        option = input()
    if option == '1':
        login()
    elif option == '2':
        signup()
    elif option == '3':
        print("Goodbye!")
        connection.close()
        sys.exit(0)
    return True

def uniqueID(userid,mode):
    global connection, cursor
    cursor.execute("SELECT uid FROM users")
    result = cursor.fetchall()
    
    # replaces row tuple with each users userID
    for r in range(len(result)):
        result[r] = result[r][0]
    if mode == "check":
        return int(userid in result)
    
    # return unique ID for user
    elif mode == "generate":
        r = 1
        while (r in result):
            r = r + 1
        return r
    
def login():
    global connection, cursor
    query = "SELECT uid, pwd FROM users WHERE uid = ? AND pwd = ?"
    print("Welcome to the login screen!")
    # checking for a unique, valid id
    isUnique = 0
    while not isUnique:
        try:
            print("User ID:",end=" ")
            userid = int(input())
            isUnique = uniqueID(userid,"check")
            if isUnique:
                break
            else:
                print("Invalid. Try again.")
        except ValueError:
            print("Invalid. Try again.")
    # checking for correct password
    pw = getpass.getpass("Password: ")
    cursor.execute(query, (userid, pw))
    
    # a successful login will break the loop
    while not cursor.fetchone():
        print("Password incorrect. Please try again.")
        pw = getpass.getpass("Password: ")
        cursor.execute(query, (userid, pw))
        
    # we now have correct login details
    print("Login successful!")
    cursor.execute("SELECT role FROM users WHERE uid = ?",(userid,))
    role = cursor.fetchone()[0]
    if role == "customer":
        customerScreen(userid)
    elif role == "sales":
        sales_screen(userid)
    
def signup():
    global connection, cursor
    
    # Enter name and email
    print("Welcome to the signup screen!")
    print("Name:",end=" ")
    name = input()
    print("Email:",end=" ")
    email = input()
    
    # Check if unique email in table
    is_unique = False
    while not is_unique:
        is_unique = True
        # check that this email is unique. i.e., it is not in the table yet.
        cursor.execute("SELECT email FROM customers")
        result = cursor.fetchall()
        for r in result:
            if email == r[0]:
                is_unique = False
                print("Email is already being used. Please choose a different email\nEmail:",end=" ")
                email = input()
                
    #Get password 
    pw = getpass.getpass("New password: ")
    # generating an id
    uid = uniqueID(0,"generate")
    cursor.execute("INSERT INTO users VALUES (?,?,?)",(uid,pw,"customer"))
    cursor.execute("INSERT INTO customers VALUES (?,?,?)",(uid,name,email))
    connection.commit()
    # print("This is where I'd put the customer menu, if I had one.")
    customerScreen(uid)
    
#region Customer

"""
Customer functionality
Customer greeting page
1. Search for products
2. Cart management & checkout
3. Viewing past orders
4. Logout
5. Quit

IMPORTANT: Session is when customerScreen starts
When user quits or logs out, the sessionEndTime is updated from null to current time
"""
def customerScreen(uid):
    #Create a new session number for the user
    sessionNum = getSessions(uid)
    createSession(uid, sessionNum)
    
    while True:
        print(
            "Welcome Customer, choose an option\n"
            "1. Search for products\n"
            "2. Cart management & checkout\n"
            "3. View past orders\n"
            "4. Logout\n"
            "5. Quit"
        )
        option = input().strip()

        if option == '1':
            searchProducts(uid, sessionNum, cursor, connection)
        elif option == '2':
            manage_cart_and_checkout(uid,sessionNum, cursor, connection) 
        elif option == '3':
            view_past_orders(uid)
        elif option == '4':
            print("Logging out...")
            sessionEndTime(uid, sessionNum)
            return        # go back to login/signup
        elif option == '5':
            print("Goodbye!")
            sessionEndTime(uid, sessionNum)
            connection.close()
            sys.exit(0)
        else:
            print("Invalid option. Please try again.\n")

def getSessions(uid):
    #get how many session the customer has had
    cursor.execute('''
                       SELECT COUNT(*) 
                       FROM sessions
                       WHERE cid = ?;
                       ''', (uid,))
    #Get how many sessions currently exists and increment by 1
    count = cursor.fetchone()[0] + 1
    return count
            
# Create new session
def createSession(uid, sessionNum):
    cursor.execute('''
                   INSERT INTO sessions(cid, sessionNo, start_time, end_time) VALUES
                   (?, ?, datetime('now'), NULL)
                   ''', (uid, sessionNum))
    connection.commit()
    return

# Update the session end time
def sessionEndTime(uid, sessionNum):
    cursor.execute('''
                   UPDATE sessions
                   SET end_time = datetime('now')
                   WHERE cid = ? and sessionNo = ? AND end_time IS NULL
                   ''', (uid, sessionNum))
    connection.commit()
    return

def view_past_orders(uid):
    cursor.execute('''
                   SELECT ono, odate, shipping_address, SUM(uprice * qty)
                   FROM orders JOIN orderlines USING(ono)
                   WHERE cid LIKE ?
                   GROUP BY ono, odate, shipping_address
                   ORDER BY odate DESC;
                   ''', (uid,))
    rows = cursor.fetchall()
    
    if not rows:
        print("No past orders.")
        return

    browse_orders(rows)

def browse_orders(rows):
    page = 0
    page_size = 5
    n = len(rows)
    
    while True:
        start = page * page_size
        end = min(start + page_size, n)
        print(f"\nResults {start+1}-{end} of {n} (page {page+1}/{(n-1)//page_size+1})")
        
        for i, (ono, odate, shipping_address, total_price) in enumerate(rows[start:end], start = 1):
            print(f"{i}) {ono}: {odate} | {shipping_address} | {total_price}")
        print("n) Next   p) Prev   r) Return\n#) Enter 1-5 to view the product")
        choice = input().strip().lower()
        
        if choice == 'r':
            return
        elif choice == 'n':
            if end >= n:
                print("Already at last page")
            else:
                page += 1
        elif choice == 'p':
            if page == 0:
                print("Already at first page")
            else:
                page -= 1
        elif choice.isdigit():
            index = int(choice)
            if 1 <= index <= (end - start):
                ono, odate, shipping_address, total_price = rows[start + index - 1]
                show_order_detail(ono, odate, shipping_address, total_price)
            else:
                print("Invalid selection")

def show_order_detail(ono, odate, shipping_address, total_price):
    cursor.execute('''
                   SELECT name, category, qty, uprice, qty * uprice
                   FROM orderlines JOIN products USING(pid)
                   WHERE ono = ?
                   ORDER BY lineNo;
                   ''', (ono,))
    
    orderlines = cursor.fetchall()

    print(f"{ono} | {odate} | {shipping_address}")
    for orderline in orderlines:
        print(f"{orderline[0]} | {orderline[1]} | {orderline[2]} | {orderline[3]} | {orderline[4]}")

    print(f"{total_price}")

    return
#endregion

#region Sales

"""
Salesperson functionality
1. View and update products
2. Get weekly sales report
3. See top-selling products
4. Logout
5. Quit

"""       
def sales_screen(uid: int) -> None:
    while True:
        print(
            "Welcome, choose an option:\n"
            "1. View and update products\n"
            "2. Get weekly sales report\n"
            "3. See top-selling products\n"
            "4. See top-viewed products\n"
            "5. Logout\n"
            "6. Quit"
        )

        option = input().strip()
        if option == '1':
            view_update_products_screen()
        elif option == '2':
            weekly_sales_report()
        elif option == '3':
            top_selling_products()
        elif option == '4':
            top_viewed_products()
        elif option == '5':
            print("Logging out...")
            return
        elif option == '6':
            print("Goodbye!")
            connection.close()
            sys.exit(0)
        else:
            print("Invalid option. Please try again.\n")

def view_update_products_screen() -> None:
    #Get list of all productIDs
    cursor.execute('''
            SELECT pid
            FROM products
            ''')
    products = [str(row[0]) for row in cursor.fetchall()]
    while True:
        print("\n" + "="*60)
        print(f"List of products: {products}")
        choice = input("Input productID (or q to quit): ").strip()
        if choice.lower() in ("q", "quit"):
            return
        elif choice not in products:
            print("Invalid choice")
            continue
        else:
            cursor.execute('''Select *
                           FROM products
                           WHERE pid = ?''', (choice,))
            product = cursor.fetchone()
            modifyProduct(product)
            return
        
#Main loop to modify a product
def modifyProduct(product):
    while True:
        # Re-read the latest product row each loop
        cursor.execute("SELECT * FROM products WHERE pid = ?", (product[0],))
        product = cursor.fetchone()
        if not product:
            print("Product was deleted. Returning.")
            return

        # product tuple: (pid, name, category, price, stock_count, descr)
        print("\n" + "="*60)
        print(f"ProductID: {product[0]}")
        print(f"Product:   {product[1]}")
        print(f"Category:  {product[2]}")
        print(f"Price:     {product[3]}")
        print(f"Stock:     {product[4]}")
        print(f"Desc:      {product[5]}")
        print("1. Update price    2. Update stock count    (r to return)")

        choice = input("Input: ").strip().lower()
        if choice in ("r", "return"):
            return

        elif choice == '1':
            raw = input(f"Current price: {product[3]}\nInput new price: ").strip()
            try:
                price = float(raw)
                if price <= 0:
                    raise ValueError
            except ValueError:
                print("Invalid price (must be a positive number).")
                continue

            cursor.execute("""
                UPDATE products
                SET price = ?
                WHERE pid = ?
            """, (price, product[0]))
            connection.commit()
            print("Price updated.")

        elif choice == '2':
            raw = input(f"Current stock count: {product[4]}\nInput new count: ").strip()
            try:
                stock_count = int(raw)
                if stock_count < 0:
                    raise ValueError
            except ValueError:
                print("Invalid stock count (must be a non-negative integer).")
                continue

            cursor.execute("""
                UPDATE products
                SET stock_count = ?
                WHERE pid = ?
            """, (stock_count, product[0]))
            connection.commit()
            print("Stock count updated.")

        else:
            print("Invalid choice")

# note this is currently working off of UTC
def weekly_sales_report() -> None:
    # Previous 7 days for report
    # Include discount for price
    cursor.execute("""
                   SELECT COUNT(DISTINCT ono), COUNT(DISTINCT pid), COUNT(DISTINCT cid), COALESCE(SUM(ol.uprice * ol.qty), 0), date('now', '-7 days'), date('now', '-1 day')
                   FROM orders o JOIN orderlines ol USING(ono)
                   WHERE odate > date('now', '-7 days')
                   AND odate < date();
                   """)
    result = cursor.fetchone()
    (orders, products, customers, sales, week_ago, today) = (result[0], result[1], result[2], result[3], result[4], result[5])
    if customers == 0:
        avg_spent = 0
    else:
        avg_spent = sales / customers

    print("\n" + "="*60)
    print(f"Weekly sales report: {week_ago} - {today}")
    print(f"Orders: {orders}")
    print(f"Distinct Products Sold: {products}")
    print(f"Customers with Purchase(s): {customers}")
    print(f"Average Spent per Customer: ${avg_spent:.2f}")
    print(f"Total Sales: ${sales:.2f}", end='')
    print("\n" + "="*60)

def top_selling_products() -> None:
    cursor.execute("""
                   WITH order_count AS (
                    SELECT name, COUNT(DISTINCT ono) AS orders
                    FROM products
                    JOIN orderlines USING(pid)
                    GROUP BY name)
                   SELECT name, orders
                   FROM order_count oc1
                   WHERE (
                    SELECT COUNT(*)
                    FROM order_count oc2
                    WHERE oc2.orders > oc1.orders) < 3
                   ORDER BY orders DESC;
                   """)
    rows = cursor.fetchall()

    print("\n" + "="*60)
    print(f"Top three most ordered products:")
    for i in range(len(rows)-1):
        print(f"{rows[i][0]}: {rows[i][1]}")
    print(f"{rows[len(rows)-1][0]}: {rows[len(rows)-1][1]}", end='')
    print("\n" + "="*60)
    print("")
    return

def top_viewed_products() -> None:
    cursor.execute("""
                   WITH view_count AS (
                    SELECT name, COUNT(*) AS views
                    FROM products
                    JOIN viewedProduct USING(pid)
                    GROUP BY name)
                   SELECT name, views
                   FROM view_count vc1
                   WHERE (
                    SELECT COUNT(*)
                    FROM view_count vc2
                    WHERE vc2.views > vc1.views) < 3
                   ORDER BY views DESC;
                   """)
    rows = cursor.fetchall()

    print("\n" + "="*60)
    print(f"Top three most viewed products:")
    for i in range(len(rows)-1):
        print(f"{rows[i][0]}: {rows[i][1]}")
    print(f"{rows[len(rows)-1][0]}: {rows[len(rows)-1][1]}", end='')
    print("\n" + "="*60)
    print("")
    return

#endregion

if __name__ == "__main__":
    global connection, cursor
    
    if len(sys.argv) < 2:
        print("Error: python miniproj1.py <db_path>")
        sys.exit(1)
        
    db_path = sys.argv[1]
        
    
    if not Path(db_path).is_file():
        print(f"Error: \"{db_path}\" is invalid file")
        sys.exit(3)
        
    try:
        connection = sqlite3.connect(db_path) 
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        while startup():
            pass

        connection.close()

    except Exception as e:
        print(f"{e} Could not connect to db")
        sys.exit(2)
