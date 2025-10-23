import sqlite3
import sys
import getpass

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

def uniqueID(userid,mode):
    global connection, cursor
    cursor.execute("SELECT uid FROM users")
    result = cursor.fetchall()
    for r in range(len(result)):
        result[r] = result[r][0]
    if mode == "check":
        return int(userid in result)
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
        print("this is where I'd put the customer menu, if I had one.")
    elif role == "sales":
        print("this is where I'd put the sales menu, if I had one.")
    
def signup():
    global connection, cursor
    print("Welcome to the signup screen!")
    print("Name:",end=" ")
    name = input()
    print("Email:",end=" ")
    email = input()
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
    pw = getpass.getpass("New password: ")
    # generating an id
    uid = uniqueID(0,"generate")
    cursor.execute("INSERT INTO users VALUES (?,?,:role)",(uid,pw,"customer"))
    cursor.execute("INSERT INTO customers VALUES (?,?,?)",(uid,name,email))
    connection.commit()
    print("This is where I'd put the customer menu, if I had one.")


if __name__ == "__main__":
    global connection, cursor
    connection = sqlite3.connect("miniproj1.db")
    cursor = connection.cursor()
    while startup():
        pass
    connection.close()