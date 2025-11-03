import tkinter as tk
from tkinter import messagebox
import sqlite3
import random

# ---------------- DATABASE SETUP ----------------
def setup_database():
    conn = sqlite3.connect("movies.db")
    c = conn.cursor()

    # Create movies table
    c.execute('''CREATE TABLE IF NOT EXISTS movies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    genre TEXT,
                    rating INTEGER
                )''')

    # Create bookings table with 'name' column added
    c.execute('''CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    movie TEXT,
                    show_time TEXT,
                    tickets INTEGER,
                    total INTEGER
                )''')

    # Insert sample data if empty
    c.execute("SELECT COUNT(*) FROM movies")
    if c.fetchone()[0] == 0:
        sample_data = [
            ("Avengers: Endgame", "Action", 5),
            ("John Wick", "Action", 4),
            ("Iron Man", "Action", 5),
            ("The Dark Knight", "Action", 5),
            ("Fast & Furious", "Action", 3),
            ("Mad Max: Fury Road", "Action", 4),
            ("Mission Impossible", "Action", 4),
            ("Gladiator", "Action", 5),

            ("The Mask", "Comedy", 4),
            ("Jumanji", "Comedy", 5),
            ("Home Alone", "Comedy", 5),
            ("The Hangover", "Comedy", 4),
            ("Yes Man", "Comedy", 3),
            ("Mr. Bean's Holiday", "Comedy", 4),
            ("Central Intelligence", "Comedy", 3),

            ("Titanic", "Romance", 5),
            ("The Notebook", "Romance", 5),
            ("La La Land", "Romance", 4),
            ("Me Before You", "Romance", 4),
            ("Dear John", "Romance", 3),
            ("The Fault in Our Stars", "Romance", 5),
            ("Twilight", "Romance", 3),

            ("The Conjuring", "Horror", 5),
            ("Annabelle", "Horror", 4),
            ("IT", "Horror", 4),
            ("Insidious", "Horror", 3),
            ("The Nun", "Horror", 3),
            ("Smile", "Horror", 4),

            ("Interstellar", "Sci-Fi", 5),
            ("Inception", "Sci-Fi", 5),
            ("The Matrix", "Sci-Fi", 5),
            ("Avatar", "Sci-Fi", 4),
            ("Star Wars", "Sci-Fi", 5),
            ("Dune", "Sci-Fi", 4),

            ("Gone Girl", "Thriller", 5),
            ("Shutter Island", "Thriller", 5),
            ("Se7en", "Thriller", 5),
            ("Prisoners", "Thriller", 4),
            ("Fight Club", "Thriller", 5),
            ("The Prestige", "Thriller", 4),

            ("Frozen", "Animation", 4),
            ("Moana", "Animation", 5),
            ("Zootopia", "Animation", 4),
            ("Coco", "Animation", 5),
            ("Toy Story", "Animation", 4),
            ("Up", "Animation", 5),

            ("Forrest Gump", "Drama", 5),
            ("The Shawshank Redemption", "Drama", 5),
            ("Green Book", "Drama", 4),
            ("Whiplash", "Drama", 5),
            ("Parasite", "Drama", 5),
            ("The Social Network", "Drama", 4)
        ]
        c.executemany("INSERT INTO movies (title, genre, rating) VALUES (?, ?, ?)", sample_data)

    conn.commit()
    conn.close()


# ---------------- MOVIE RECOMMENDATION FUNCTION ----------------
def recommend_movies():
    genre = genre_var.get()
    rating = rating_var.get()

    if genre == "" or rating == "":
        messagebox.showwarning("Input Error", "Please select both genre and rating!")
        return

    rating = int(rating)

    conn = sqlite3.connect("movies.db")
    c = conn.cursor()
    c.execute("SELECT title FROM movies WHERE genre=? AND rating>=?", (genre, rating))
    available_movies = [row[0] for row in c.fetchall()]
    conn.close()

    if not available_movies:
        result_label.config(
            text="No movies found for this genre and rating.",
            fg="#ffffff", bg="#ff5252"
        )
        movie_listbox.delete(0, tk.END)
        book_btn.config(state="disabled")
    else:
        selected = random.sample(available_movies, min(3, len(available_movies)))
        result_label.config(
            text=f"Recommended Movies (Rating {rating}+):",
            fg="#222", bg="#b2f2bb"
        )

        movie_listbox.delete(0, tk.END)
        for m in selected:
            movie_listbox.insert(tk.END, m)
        book_btn.config(state="normal")


# ---------------- BOOKING WINDOW ----------------
def open_booking_window():
    selected = movie_listbox.get(tk.ACTIVE)
    if not selected:
        messagebox.showerror("No Movie Selected", "Please select a movie to book.")
        return

    booking_win = tk.Toplevel(root)
    booking_win.title("Book Ticket")
    booking_win.geometry("350x400")
    booking_win.config(bg="#222831")

    tk.Label(booking_win, text=f"Book Ticket for\n{selected}", font=("Arial", 14, "bold"),
             bg="#222831", fg="#00adb5").pack(pady=20)

    # Name input
    tk.Label(booking_win, text="Enter Your Name:", bg="#222831", fg="#eeeeee", font=("Arial", 11)).pack(pady=5)
    name_entry = tk.Entry(booking_win, font=("Arial", 11))
    name_entry.pack(pady=5)

    tk.Label(booking_win, text="Number of Tickets:", bg="#222831", fg="#eeeeee", font=("Arial", 11)).pack(pady=5)
    ticket_entry = tk.Entry(booking_win, font=("Arial", 11))
    ticket_entry.pack(pady=5)

    tk.Label(booking_win, text="Select Show Time:", bg="#222831", fg="#eeeeee", font=("Arial", 11)).pack(pady=5)
    time_var = tk.StringVar()
    show_times = ["10:00 AM", "1:00 PM", "4:00 PM", "7:00 PM", "10:00 PM"]
    time_menu = tk.OptionMenu(booking_win, time_var, *show_times)
    time_menu.config(bg="#393e46", fg="white", width=15)
    time_menu.pack(pady=5)

    def confirm_booking():
        name = name_entry.get().strip()
        tickets = ticket_entry.get()
        show_time = time_var.get()
        if not name or not tickets or not show_time:
            messagebox.showwarning("Incomplete", "Please fill all booking details.")
            return
        try:
            tickets = int(tickets)
        except:
            messagebox.showerror("Error", "Enter a valid number of tickets.")
            return
        total = tickets * 150

        # Store booking in database
        conn = sqlite3.connect("movies.db")
        c = conn.cursor()
        c.execute("INSERT INTO bookings (name, movie, show_time, tickets, total) VALUES (?, ?, ?, ?, ?)",
                  (name, selected, show_time, tickets, total))
        conn.commit()
        conn.close()

        messagebox.showinfo("Booking Confirmed",
                            f"Name: {name}\nMovie: {selected}\nTime: {show_time}\nTickets: {tickets}\nTotal: ₹{total}\n\nEnjoy your movie!")
        booking_win.destroy()

    tk.Button(booking_win, text="Confirm Booking", bg="#00adb5", fg="white",
              font=("Arial", 11, "bold"), width=20, command=confirm_booking).pack(pady=15)


# ---------------- VIEW BOOKINGS FUNCTION ----------------
def view_bookings():
    conn = sqlite3.connect("movies.db")
    c = conn.cursor()
    c.execute("SELECT name, movie, show_time, tickets, total FROM bookings")
    records = c.fetchall()
    conn.close()

    if not records:
        messagebox.showinfo("Bookings", "No bookings found yet!")
        return

    bookings_win = tk.Toplevel(root)
    bookings_win.title("All Bookings")
    bookings_win.geometry("450x420")
    bookings_win.config(bg="#1c1c1c")

    tk.Label(bookings_win, text="Your Previous Bookings", font=("Arial", 14, "bold"),
             bg="#1c1c1c", fg="#00ffff").pack(pady=10)

    listbox = tk.Listbox(bookings_win, font=("Arial", 11), width=55, height=15,
                         bg="#263238", fg="white", selectbackground="#00bfa5")
    listbox.pack(pady=10)

    for record in records:
        name, movie, show_time, tickets, total = record
        listbox.insert(tk.END, f"{name} | {movie} | {show_time} | {tickets} Ticket(s) | ₹{total}")


# ---------------- GUI SETUP ----------------
setup_database()

root = tk.Tk()
root.title("Movie Recommendation & Ticket Booking System")
root.geometry("700x700")
root.config(bg="#121212")

# ---------------- Title ----------------
title_label = tk.Label(root, text="🎬 Movie Recommendation System",
                       font=("Comic Sans MS", 20, "bold"), bg="#121212", fg="#00ffff")
title_label.pack(pady=25)

subtitle = tk.Label(root, text="Select Genre and Rating to Get Movie Suggestions",
                    font=("Arial", 12, "italic"), bg="#121212", fg="#cccccc")
subtitle.pack(pady=5)

# ---------------- Genre ----------------
genre_label = tk.Label(root, text="Choose Genre:", font=("Arial", 13, "bold"),
                       bg="#121212", fg="#ffcc00")
genre_label.pack(pady=10)

genre_var = tk.StringVar()
conn = sqlite3.connect("movies.db")
c = conn.cursor()
c.execute("SELECT DISTINCT genre FROM movies")
genres = [row[0] for row in c.fetchall()]
conn.close()

genre_menu = tk.OptionMenu(root, genre_var, *genres)
genre_menu.config(font=("Arial", 12), bg="#0097a7", fg="white", width=20, relief="ridge")
genre_menu.pack(pady=10)

# ---------------- Rating ----------------
rating_label = tk.Label(root, text="Minimum Rating:", font=("Arial", 13, "bold"),
                        bg="#121212", fg="#ffcc00")
rating_label.pack(pady=10)

rating_var = tk.StringVar()
ratings = ["3", "4", "5"]
rating_menu = tk.OptionMenu(root, rating_var, *ratings)
rating_menu.config(font=("Arial", 12), bg="#00796b", fg="white", width=10, relief="ridge")
rating_menu.pack(pady=10)

# ---------------- Recommend Button ----------------
recommend_btn = tk.Button(root, text="Recommend Movies", command=recommend_movies,
                          font=("Arial Rounded MT Bold", 13), bg="#4CAF50", fg="white",
                          width=25, relief="raised", activebackground="#81c784", cursor="hand2")
recommend_btn.pack(pady=20)

# ---------------- Result Label & Listbox ----------------
result_label = tk.Label(root, text="", font=("Arial", 14, "italic"), bg="#121212",
                        fg="#ffffff", wraplength=500, justify="center")
result_label.pack(pady=5)

movie_listbox = tk.Listbox(root, font=("Arial", 12), width=50, height=5,
                           bg="#263238", fg="white", selectbackground="#00bfa5")
movie_listbox.pack(pady=10)

# ---------------- Buttons ----------------
book_btn = tk.Button(root, text="Book Selected Movie", command=open_booking_window,
                     font=("Arial", 12, "bold"), bg="#03a9f4", fg="white",
                     width=25, relief="raised", cursor="hand2", state="disabled")
book_btn.pack(pady=15)

view_btn = tk.Button(root, text="View All Bookings", command=view_bookings,
                     font=("Arial", 12, "bold"), bg="#9c27b0", fg="white",
                     width=20, relief="raised", cursor="hand2")
view_btn.pack(pady=5)

exit_btn = tk.Button(root, text="Exit", command=root.destroy, bg="#e91e63", fg="white",
                     font=("Arial", 12, "bold"), width=12, relief="ridge")
exit_btn.pack(pady=10)

# ---------------- Footer ----------------
footer_label = tk.Label(root, text="Developed by Muskan Rana (MCA)",
                        font=("Arial", 10, "italic"), bg="#121212", fg="#aaaaaa")
footer_label.pack(side="bottom", pady=10)

root.mainloop()
