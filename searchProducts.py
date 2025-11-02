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
        print("Search for products\nEnter a keyword (\'r\' to go back)")
        keyword = input().strip().lower()
        if keyword == 'r':
            return #back to menu
        
        #enter in search table the cid, sessionNumber, timestamp, and keyword
        cursor.execute('''INSERT INTO search(cid, sessionNo, ts, query) VALUES
                       (?, ?, datetime('now'), ?)''', (uid, sessionNum, keyword))
        connection.commit()
        
        #search for products

        terms = keyword.split()  # ['blue', 'book', 'page']

        # one clause per term; we'll join the CLAUSES with AND
        clauses = ["(lower(name) LIKE ? OR lower(descr) LIKE ?)"] * len(terms)
        where_sql = " AND ".join(clauses)

        sql = f"SELECT * FROM products WHERE {where_sql}"
        params = []
        for t in terms:
            params.append(f"%{t}%")  # for lower(name) LIKE ?
            params.append(f"%{t}%")  # for lower(descr) LIKE ?
            
        cursor.execute(sql, params)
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
        # Refresh stock from DB 
        # SELECT stock AS stock_count FROM products WHERE pid = ?
        cursor.execute("SELECT stock_count FROM products WHERE pid = ?", (pid,))
        row = cursor.fetchone()
        if not row:
            print("Product no longer available.")
            return
        stock_count = row[0]

        # get current qty in this cart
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
        choice = input("#) Add to cart quantity (qty = 1 on blank)\nr) Return\nChoice: ").strip().lower()

        # add 1 on blank
        if not choice:
            choice = '1'
        
        if choice == 'r':
            return
        
        # check if is digit
        if not choice.isdigit():
            print("Enter a positive integer")
            continue

        add_qty = int(choice)
        if add_qty <= 0:
            print("Quantity must be positive integer")
            
        if stock_count <= 0:
            print("Out of stock")
            continue

        # try to bump qty (capped by stock)
        cursor.execute(
            """
            UPDATE cart
            SET qty = MIN(qty + ?, ?)
            WHERE cid = ? AND sessionNo = ? AND pid = ?
            """,
            (add_qty, stock_count, uid, sessionNum, pid)
        )

        if cursor.rowcount == 0:
            # row didn't exist, insert fresh (also capped)
            cursor.execute(
                """
                INSERT INTO cart (cid, sessionNo, pid, qty)
                VALUES (?, ?, ?, ?)
                """,
                (uid, sessionNum, pid, min(add_qty, stock_count))
            )

        connection.commit()

        # show updated qty & remaining stock
        cursor.execute(
            "SELECT qty FROM cart WHERE cid = ? AND sessionNo = ? AND pid = ?",
            (uid, sessionNum, pid)
        )
        new_qty = cursor.fetchone()[0]
        actually_added = new_qty - current_qty

        if actually_added == 0:
            print(f"\nCannot add {add_qty}; at the stock limit ({stock_count}).")
        else:
            print(f"\nAdded {actually_added} item(s). In your cart: {new_qty} | Remaining stock: {max(stock_count - new_qty, 0)}")
