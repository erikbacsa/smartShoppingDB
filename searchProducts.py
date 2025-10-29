"""
Product search is case-insensitive
Search matches using keyword either from product name or description
Each search is recorded in the search table
results are displayed five products per page
NEXT and PREV navigate between pages
When user selects a product, detailed information given
"""
def searchProducts(uid, sessionNum, cursor, connection):
    while True:
        print("Search for products\nEnter a keyword (\'return\' to go back)")
        keyword = input().strip().lower()
        if keyword == 'return':
            return #back to menu
        
        #enter in search table the cid, sessionNumber, timestamp, and keyword
        cursor.execute('''INSERT INTO search(cid, sessionNo, ts, query) VALUES
                       (?, ?, datetime('now'), ?)''', (uid, sessionNum, keyword))
        connection.commit()
        
        #search for products
        like = f"%{keyword}%"
        cursor.execute('''SELECT * 
                       FROM products
                       WHERE lower(name) LIKE ? 
                       OR lower(descr) LIKE ? 
                       ''', (like, like))
        rows = cursor.fetchall()
        
        if not rows:
            print("No products matched. Try another keyword.\n")
            continue
        
        # pass DB handles along
        browseProducts(uid, sessionNum, rows, cursor, connection)
        

# Browse the products we have selected that match the keyword
# Create a viewedProduct session whenever the user selects the product
def browseProducts(uid, sessionNum, rows, cursor, connection):
    page = 0
    page_size = 5
    n = len(rows)
    
    while True:
        start = page * page_size
        end = min(start + page_size, n)
        print(f"\nResults {start+1}-{end} of {n} (page {page+1}/{(n-1)//page_size+1})")
        
        for i, (pid, name, category, price, stock, descr) in enumerate(rows[start:end], start = 1):
            print(f"{i}) {name}")
            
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
                pid, name, category, price, stock, descr = rows[start + index - 1]
                # pass DB handles along
                show_product_detail(uid, sessionNum, pid, name, category, price, stock, descr, cursor, connection)
            else:
                print("Invalid selection")
                
        else:
            print("Invalid choice.")
            
def show_product_detail(uid, sessionNum, pid, name, category, price, stock, descr, cursor, connection):
    # Log the view with full timestamp
    cursor.execute(
        """INSERT INTO viewedProduct (cid, sessionNo, ts, pid)
           VALUES (?, ?, datetime('now'), ?)""",
        (uid, sessionNum, pid)
    )
    connection.commit()

    while True:
        # Refresh stock from DB (don't rely on the stale 'stock' arg)
        #   SELECT stock AS stock_count FROM products WHERE pid = ?
        cursor.execute("SELECT stock_count FROM products WHERE pid = ?", (pid,))
        row = cursor.fetchone()
        if not row:
            print("Product no longer available.")
            return
        stock_count = row[0]

        # Current qty in this cart
        cursor.execute(
            "SELECT qty FROM cart WHERE cid = ? AND sessionNo = ? AND pid = ?",
            (uid, sessionNum, pid)
        )
        r = cursor.fetchone()
        current_qty = r[0] if r else 0

        print("\n" + "="*60)
        print(f"{name} (#{pid})")
        print(f"Category: {category}")
        print(f"Price: ${price:.2f}")
        print(f"In stock: {stock_count}")
        print(f"In your cart: {current_qty}")
        print(f"Description: {descr}")
        print("="*60)
        choice = input("1) Add to cart (qty += 1)   r) Return\nChoice: ").strip().lower()

        if choice != '1':
            return

        if current_qty >= stock_count:
            print("Cannot add more you've reached available stock.")
            continue

        if r is None:
            # First add -> create cart row with qty=1
            cursor.execute(
                "INSERT INTO cart (cid, sessionNo, pid, qty) VALUES (?, ?, ?, 1)",
                (uid, sessionNum, pid)
            )
        else:
            # Increment but not beyond stock
            cursor.execute(
                """UPDATE cart
                   SET qty = qty + 1
                   WHERE cid = ? AND sessionNo = ? AND pid = ? AND qty < ?""",
                (uid, sessionNum, pid, stock_count)
            )
        connection.commit()

        # Show updated qty & remaining stock
        cursor.execute(
            "SELECT qty FROM cart WHERE cid = ? AND sessionNo = ? AND pid = ?",
            (uid, sessionNum, pid)
        )
        new_qty = cursor.fetchone()[0]
        print(f"\nAdded 1 product.\nIn your cart: {new_qty} | Remaining stock: {max(stock_count - new_qty, 0)}") 
