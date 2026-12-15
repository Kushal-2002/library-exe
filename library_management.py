# Library Management System
# CBSE Class XII - Computer Science (083) Project
# Front end : Python 3      Back end : MySQL    Connector : mysql-connector-python

import mysql.connector as sqltor
import datetime

LOAN_DAYS = 14            # number of days a book can be kept without fine
FINE_PER_DAY = 2          # fine (in rupees) for every extra day

mycon = sqltor.connect(host="localhost", user="root", password="root")
cur = mycon.cursor()
cur.execute("CREATE DATABASE IF NOT EXISTS librarydb")
cur.execute("USE librarydb")


def create_tables():
    cur.execute("CREATE TABLE IF NOT EXISTS books (book_id INT PRIMARY KEY, "
                "title VARCHAR(50), author VARCHAR(40), copies INT)")
    cur.execute("CREATE TABLE IF NOT EXISTS members (member_id INT PRIMARY KEY, "
                "name VARCHAR(40), phone VARCHAR(15))")
    cur.execute("CREATE TABLE IF NOT EXISTS issue (issue_id INT PRIMARY KEY, "
                "book_id INT, member_id INT, issue_date DATE, "
                "return_date DATE, fine INT)")
    mycon.commit()


def add_book():
    book_id = int(input("Enter book id: "))
    cur.execute("SELECT * FROM books WHERE book_id = %s", (book_id,))
    if cur.fetchone() is not None:
        print("Book id already exists!")
        return
    title = input("Enter title: ")
    author = input("Enter author: ")
    copies = int(input("Enter number of copies: "))
    cur.execute("INSERT INTO books VALUES (%s, %s, %s, %s)",
                (book_id, title, author, copies))
    mycon.commit()
    print("Book added successfully.")


def add_member():
    member_id = int(input("Enter member id: "))
    cur.execute("SELECT * FROM members WHERE member_id = %s", (member_id,))
    if cur.fetchone() is not None:
        print("Member id already exists!")
        return
    name = input("Enter member name: ")
    phone = input("Enter phone number: ")
    cur.execute("INSERT INTO members VALUES (%s, %s, %s)", (member_id, name, phone))
    mycon.commit()
    print("Member added successfully.")


def display_books():
    cur.execute("SELECT * FROM books ORDER BY book_id")
    data = cur.fetchall()
    if len(data) == 0:
        print("No books in the library.")
        return
    print("{:<6}{:<32}{:<20}{:<6}".format("ID", "Title", "Author", "Copies"))
    print("-" * 64)
    for row in data:
        print("{:<6}{:<32}{:<20}{:<6}".format(row[0], row[1], row[2], row[3]))


def search_book():
    word = input("Enter title or part of the title: ")
    cur.execute("SELECT * FROM books WHERE title LIKE %s", ("%" + word + "%",))
    data = cur.fetchall()
    if len(data) == 0:
        print("No matching book found.")
    else:
        print(len(data), "book(s) found:")
        for row in data:
            print("ID:", row[0], "| Title:", row[1], "| Copies:", row[3])


def issue_book():
    member_id = int(input("Enter member id: "))
    cur.execute("SELECT name FROM members WHERE member_id = %s", (member_id,))
    member = cur.fetchone()
    if member is None:
        print("Member not found!")
        return
    book_id = int(input("Enter book id: "))
    cur.execute("SELECT title, copies FROM books WHERE book_id = %s", (book_id,))
    book = cur.fetchone()
    if book is None:
        print("Book not found!")
        return
    if book[1] == 0:
        print("Sorry, no copy of", book[0], "is available now.")
        return
    cur.execute("SELECT MAX(issue_id) FROM issue")
    last = cur.fetchone()[0]
    if last is None:
        issue_id = 1
    else:
        issue_id = last + 1
    today = datetime.date.today()
    due = today + datetime.timedelta(days=LOAN_DAYS)
    query = "INSERT INTO issue (issue_id, book_id, member_id, issue_date) " \
            "VALUES (%s, %s, %s, %s)"
    cur.execute(query, (issue_id, book_id, member_id, str(today)))
    cur.execute("UPDATE books SET copies = copies - 1 WHERE book_id = %s", (book_id,))
    mycon.commit()
    print("Issue id", issue_id, "-", book[0], "issued to", member[0])
    print("Please return it on or before", due)


def return_book():
    issue_id = int(input("Enter issue id: "))
    query = "SELECT book_id, issue_date FROM issue " \
            "WHERE issue_id = %s AND return_date IS NULL"
    cur.execute(query, (issue_id,))
    rec = cur.fetchone()
    if rec is None:
        print("No pending issue found with this id.")
        return
    issued_on = datetime.datetime.strptime(str(rec[1])[:10], "%Y-%m-%d").date()
    today = datetime.date.today()
    days = (today - issued_on).days
    fine = 0
    if days > LOAN_DAYS:
        fine = (days - LOAN_DAYS) * FINE_PER_DAY
    cur.execute("UPDATE issue SET return_date = %s, fine = %s WHERE issue_id = %s",
                (str(today), fine, issue_id))
    cur.execute("UPDATE books SET copies = copies + 1 WHERE book_id = %s", (rec[0],))
    mycon.commit()
    print("Book returned after", days, "day(s).")
    if fine > 0:
        print("Late fine to be paid: Rs.", fine)
    else:
        print("No fine. Thank you!")


def display_issued():
    query = "SELECT i.issue_id, b.title, m.name, i.issue_date " \
            "FROM issue i, books b, members m " \
            "WHERE i.book_id = b.book_id AND i.member_id = m.member_id " \
            "AND i.return_date IS NULL ORDER BY i.issue_id"
    cur.execute(query)
    data = cur.fetchall()
    if len(data) == 0:
        print("No books are currently issued.")
        return
    print("{:<10}{:<32}{:<14}{:<12}".format("Issue ID", "Title", "Member", "Issued on"))
    print("-" * 68)
    for row in data:
        print("{:<10}{:<32}{:<14}{:<12}".format(row[0], row[1], row[2], str(row[3])[:10]))


def delete_book():
    book_id = int(input("Enter book id to delete: "))
    cur.execute("SELECT COUNT(*) FROM issue WHERE book_id = %s "
                "AND return_date IS NULL", (book_id,))
    if cur.fetchone()[0] > 0:
        print("Cannot delete: this book is currently issued.")
        return
    cur.execute("DELETE FROM books WHERE book_id = %s", (book_id,))
    mycon.commit()
    if cur.rowcount > 0:
        print("Book deleted successfully.")
    else:
        print("Book not found.")


create_tables()
while True:
    print("\n============ LIBRARY MANAGEMENT SYSTEM ============")
    print("1.Add Book  2.Add Member  3.Display Books  4.Search Book  5.Issue Book")
    print("6.Return Book  7.Issued Books  8.Delete Book  9.Exit")
    choice = input("Enter your choice (1-9): ")
    if choice == "1":
        add_book()
    elif choice == "2":
        add_member()
    elif choice == "3":
        display_books()
    elif choice == "4":
        search_book()
    elif choice == "5":
        issue_book()
    elif choice == "6":
        return_book()
    elif choice == "7":
        display_issued()
    elif choice == "8":
        delete_book()
    elif choice == "9":
        print("Thank you for using the Library Management System.")
        mycon.close()
        break
    else:
        print("Invalid choice! Please try again.")
