import sqlite3
import sys
import getpass
import hashlib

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
        sys.exit(0)
    return True

def hash_password(password):
    # remove this later or keep this if we learn what we need.
    # alg = hashlib.sha256()
    # alg.update(password.encode('utf-8'))
    # return alg.hexdigest()
    return password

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
    pw = hash_password(pw)
    cursor.execute(query, (userid, pw))
    
    # a successful login will break the loop
    while not cursor.fetchone():
        print("Password incorrect. Please try again.")
        pw = getpass.getpass("Password: ")
        pw = hash_password(pw)
        cursor.execute(query, (userid, pw))
        
    # we now have correct login details
    print("Login successful!")
    cursor.execute("SELECT role FROM users WHERE uid = ?",(userid,))
    role = cursor.fetchone()[0]
    if role == "customer":
        customerScreen(userid)
    elif role == "sales":
        print("this is where I'd put the sales menu, if I had one.")
    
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
                
    #Get password and hash encode it 
    pw = getpass.getpass("New password: ")
    pw = hash_password(pw)
    # generating an id
    uid = uniqueID(0,"generate")
    cursor.execute("INSERT INTO users VALUES (?,?,?)",(uid,pw,"customer"))
    cursor.execute("INSERT INTO customers VALUES (?,?,?)",(uid,name,email))
    connection.commit()
    # print("This is where I'd put the customer menu, if I had one.")
    customerScreen(uid)
    
    
"""
Customer functionality
Customer greeting page
1. Search for products
2. Cart management & checkout
3. Viewing past orders
4. Logout
5. Quit

IMPORTANT: Session is when customerScreen stats.
When user quits or  logsout, the sessionEndTime is updated from null to current time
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
            search_products(uid, sessionNum)
        elif option == '2':
            manage_cart_and_checkout(uid) 
        elif option == '3':
            view_past_orders(uid)
        elif option == '4':
            print("Logging out...")
            sessionEndTime(uid, sessionNum)
            return        # go back to login/signup
        elif option == '5':
            print("Goodbye!")
            sessionEndTime(uid, sessionNum)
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
            
def createSession(uid, sessionNum):
    #Create a new sessions
    cursor.execute('''
                   INSERT INTO sessions(cid, sessionNo, start_time, end_time) VALUES
                   (?, ?, datetime('now'), NULL)
                   ''', (uid, sessionNum))
    connection.commit()
    return

def sessionEndTime(uid, sessionNum):
    cursor.execute('''
                   UPDATE sessions
                   SET end_time = datetime('now')
                   WHERE cid = ? and sessionNo = ? AND end_time IS NULL
                   ''', (uid, sessionNum))
    connection.commit()
    return
            
"""
Product search is case-insensitive
Search matches using keyword either from product name or description
Each search is recorded in the search table
results are displayed five products per page
NEXT and PREV navigate between pages
When user selects a product, detailed information given
"""
def search_products(uid, sessionNum):
    while True:
        print("Search for products\n Enter a keyword (quit to return)")
        keyword = input().strip().lower()
        if keyword == 'quit':
            return #back to menu
        
        #enter in search table the cid, sessionNumber, timestamp, and keyword
        cursor.execute('''INSERT INTO search(cid, sessionNo, ts, query) VALUES
                       (?, ?, date('now'), ?)''', (uid, sessionNum, keyword))
        connection.commit()
        
        #search for products
        like = f"%{keyword}%"
        cursor.execute('''SELECT * 
                       FROM products
                       WHERE name LIKE ?
                       OR descr LIKE ?
                       ''', (like, like))
        rows = cursor.fetchall()
        
        if not rows:
            print("No products matched. Try another keyword.\n")
            continue
        
        browseProducts(uid, sessionNum, rows)
        

def browseProducts(uid, sessionNum, rows):
    
    while True:
        print("1. Next\n 2. Prev\n3.Return")
        option = input.strip()
        if option == '3':
            return

def manage_cart_and_checkout(uid):
    pass

def view_past_orders(uid):
    pass


if __name__ == "__main__":
    global connection, cursor
    connection = sqlite3.connect("miniproj1.db")
    cursor = connection.cursor()
    while startup():
        pass

    connection.close()
