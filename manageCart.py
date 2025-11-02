"""
createIndexedCart creates a list of tuples for easy data access behind the scenes and an index for printing and user input
printCart creates a cart list through createIndexedCart and prints its
removeItem allows users to remove items from the cart if there is something inside already
changeQuantity allows users to adjust the quantity of an item in the cart as long as it is inside (i.e. cart is not empty and contains the item being checked)
genOrderNum generates a new, unique order number similar to the user id generation algorithm
checkOut allows the user to place the order, checking that the cart is not empty, creating the data in the database, then committing on confirmation and rolling back otherwise
manage_cart_and_checkout is the "main" function that calls the rest of them by allowing the user to navigate menus or back out.
"""

def createIndexedCart(uid, sessionNum, cursor, connection):
    cursor.execute("SELECT products.name, cart.qty, products.pid FROM products, cart WHERE cart.cid=? AND cart.sessionNo=? AND products.pid=cart.pid", (uid,sessionNum))
    unformatted_cart = cursor.fetchall()
    formatted_cart = []
    for i in range(len(unformatted_cart)):
        formatted_cart.append((i+1,unformatted_cart[i][0],unformatted_cart[i][1],unformatted_cart[i][2]))
    return formatted_cart

def printCart(uid,sessionNum, cursor, connection):
    cart = createIndexedCart(uid, sessionNum, cursor, connection)
    for i in range (len(cart)):
            print(f"{cart[i][0]}. {cart[i][1]} qty:{cart[i][2]}")
    return

def removeItem(uid,sessionNum, cursor, connection):
    while True:
        cart = createIndexedCart(uid,sessionNum,cursor,connection)
        if len(cart) == 0:
            print("Cart is empty.")
            return
        printCart(uid,sessionNum, cursor, connection)
        indexList = []
        for row in cart:
            indexList.append(str(row[0]))
        print("Which item would you like to remove? Use the index in the cart list, or type r to return.")
        option = input()
        if option == 'r':
            return
        else:
            while option not in indexList:
                print("Item not found. Try again, or press r to return:")
                option = input()
                if option == 'r':
                    return
        print(f"Removing {cart[int(option)-1][1]} from cart...")
        cursor.execute("DELETE FROM cart WHERE cid=? AND sessionNo=? AND pid=?",(uid,sessionNum,cart[int(option)-1][3]))
        connection.commit()

def changeQuantity(uid,sessionNum,cursor,connection):
    while True:
        cart = createIndexedCart(uid,sessionNum,cursor,connection)
        if len(cart) == 0:
            print("Cart is empty.")
            return
        printCart(uid,sessionNum, cursor, connection)
        indexList = []
        for row in cart:
            indexList.append(str(row[0]))
        print("Which item would you like to adjust? Use the index in the cart list, or type r to return.")
        option = input()
        if option == 'r':
            return
        else:
            while option not in indexList:
                print("Item not found. Try again, or press r to return:")
                option = input()
                if option == 'r':
                    return
        cursor.execute("SELECT stock_count FROM products WHERE pid=?",(cart[int(option)-1][3],))
        stock = int(cursor.fetchone()[0])
        print("Insert new quantity.")
        qty = input()
        while not qty.isnumeric or int(qty) < 1 or int(qty) > stock:
            print("Invalid input. Try again:")
            qty = input()
        cursor.execute("UPDATE cart SET qty=? WHERE cid=? AND sessionNo=? AND pid=?",(int(qty),uid,sessionNum,cart[int(option)-1][3]))
        connection.commit()
    
def genOrderNum(cursor,connection):
    cursor.execute("SELECT ono FROM orders")
    result = cursor.fetchall()
    for r in range(len(result)):
        result[r] = result[r][0]
    r = 9001
    while (r in result):
        r += 1
    return r

def checkOut(uid,sessionNum,cursor,connection):
    # stage the database changes, then rollback if there is no confirmation and commit if there is.
    ono = genOrderNum(cursor,connection)
    print("Enter your address:")
    address = input()
    olines = []
    cart = createIndexedCart(uid,sessionNum,cursor,connection)
    if len(cart) == 0:
        print("Cart is empty.")
        return
    rownum = 1
    for row in cart:
        cursor.execute("SELECT price FROM products WHERE pid=?",(row[3],))
        price = cursor.fetchone()[0]
        olines.append((ono,rownum,row[3],row[2],price))
        # get stock of the current item
        #cursor.execute("SELECT stock_count FROM products WHERE pid=?",(row[3],))
        #stock = cursor.fetchone()[0]
        #print(f"quantity ordered: {row[2]}, stock: {stock}")
        #if (stock - row[2]) < 0:
            #print("Order could not be completed due to insufficient stock.")
            #connection.rollback()
            #return
        cursor.execute("UPDATE products SET stock_count = stock_count - ? WHERE pid=?",(row[2],row[3])) #update stock
        rownum += 1
    cursor.execute("INSERT INTO orders VALUES(?,?,?,datetime('now'),?)",(ono,uid,sessionNum,address))
    cursor.executemany("INSERT INTO orderLines VALUES(?,?,?,?,?)",olines)
    print("Input Y to confirm order, or anything else to go back:")
    confirmation = input()
    if confirmation == 'Y':
        for row in cart:
            cursor.execute("SELECT stock_count FROM products WHERE pid=?",(row[3],))
            stock = cursor.fetchone()[0]
            if stock < 0:
                print("Order could not be completed due to insufficient stock.")
                connection.rollback()
                return
        cursor.execute("DELETE FROM cart WHERE cid=? AND sessionNo=?",(uid,sessionNum))
        connection.commit()
        return
    else:
        connection.rollback()
        return

    


def manage_cart_and_checkout(uid,sessionNum, cursor, connection):
    while True:
        if len(createIndexedCart(uid,sessionNum, cursor, connection))!=0:
            print("Current cart:")
            printCart(uid,sessionNum, cursor, connection)
        print("What would you like to do?\n1. Remove item\n2. Change quantity of item\n3. Check out\n4. Return")
        option = input()
        while(option not in ["1", "2", "3", "4"]):
            print("Not a valid input.")
            print("What would you like to do?\n1. Remove item\n2. Change quantity of item\n3. Check out\n4. Return")
            option = input()
        if option == '1':
            removeItem(uid,sessionNum,cursor,connection)
        elif option == '2':
            changeQuantity(uid,sessionNum,cursor,connection)
        elif option == '3':
            checkOut(uid,sessionNum,cursor,connection)
        elif option == '4':

            return
