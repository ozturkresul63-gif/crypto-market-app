from PIL import Image, ImageTk
import io
import tkinter as tk
import requests
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

icon_cache = {}

url = "https://api.coingecko.com/api/v3/coins/markets"

params = {
    "vs_currency": "usd",
    "order": "market_cap_desc",
    "per_page": 20,
    "page": 1,
    "sparkline": "false"
}
def get_market():
    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        if not isinstance(data, list):
            return
        for i, coin in enumerate(data):
            rank = coin["market_cap_rank"]
            price = coin["current_price"]
            change_value = coin["price_change_percentage_24h"]

            icon_label, rank_label, coin_label, price_label, change_label = rows[i]

            rank_label.config(text=rank)

            img_url = coin["image"]

            if img_url not in icon_cache:
                img_data = requests.get(img_url, timeout=10).content
                image = Image.open(io.BytesIO(img_data)).resize((20,20))
                icon_cache[img_url] = ImageTk.PhotoImage(image)

            photo = icon_cache[img_url]

            icon_label.config(image=photo)
            icon_label.image = photo

            coin_label.config(text=f"{coin['symbol'].upper()}  {coin['name']}")
            coin_id = coin["id"]
            coin_name = coin["name"]
            coin_label.bind(
                "<Double-Button-1>",
                lambda e, cid=coin_id, cname=coin_name: open_chart(cid, cname)
            )
            price_label.config(text=f"${price:,.2f}")

            if change_value > 0:
                symbol = "\u25B2"
                color = "green"
            else:
                symbol ="\u25BC"
                color = "red"
            change_label.config(text=f"{symbol} {change_value:.2f}%", fg=color)

    except Exception as e:
        print("API hatası:", e)

def get_chart_data(coin_id):
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {
        "vs_currency": "usd",
        "days": "1"
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        prices = data["prices"]
        values = [p[1] for p in prices]

        return values
    except:
        return []
    
def open_chart(coin_id, coin_name):
    values = get_chart_data(coin_id)
    if not values:
        return
    
    chart_window = tk.Toplevel()
    chart_window.title(f"{coin_name} Chart")
    chart_window.geometry("500x300")
    chart_window.configure(bg="#121212")

    fig = plt.Figure(figsize=(5,3), facecolor="#121212")
    ax = fig.add_subplot(111)

    ax.set_facecolor("#121212")
    ax.plot(values, color="#00ff9f", linewidth=2)

    ax.tick_params(colors="white")
    ax.spines["bottom"].set_color("white")
    ax.spines["left"].set_color("white")

    canvas = FigureCanvasTkAgg(fig, master=chart_window)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

def refresh():
    get_market()
    window.after(30000, refresh)

window = tk.Tk()
window.title("Crypto Market")
window.geometry("500x520")
window.configure(bg="#121212")

canvas = tk.Canvas(window, bg="#121212", highlightthickness=0)
scrollbar  = tk.Scrollbar(window, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas, bg="#121212")
scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)
header_rank = tk.Label(scrollable_frame, text="Rank", bg="#121212", fg="white", font=("Segoe UI",11,"bold"))
header_coin = tk.Label(scrollable_frame, text="Coin", bg="#121212", fg="white", font=("Segoe UI",11,"bold"))
header_price = tk.Label(scrollable_frame, text="Price", bg="#121212", fg="white", font=("Segoe UI",11,"bold"))
header_change = tk.Label(scrollable_frame, text="24h", bg="#121212", fg="white", font=("Segoe UI",11,"bold"))

header_rank.grid(row=0, column=1, padx=10)
header_coin.grid(row=0, column=2, padx=10)
header_price.grid(row=0, column=3, padx=10)
header_change.grid(row=0, column=4, padx=10)

header_icon = tk.Label(scrollable_frame, text="", bg="#121212")
header_icon.grid(row=0, column=0)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)
canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")
button_frame = tk.Frame(window, bg="#121212")
button_frame.pack(fill="x")

rows = []

def on_enter(e):
    e.widget.config(bg="#535353")
def on_leave(e):
    e.widget.config(bg="#121212")

for i in range(20):
    icon = tk.Label(scrollable_frame, bg="#121212")
    icon.bind("<Enter>", on_enter)
    icon.bind("<Leave>", on_leave)

    rank = tk.Label(scrollable_frame, text="", bg="#121212", fg="white")
    rank.bind("<Enter>", on_enter)
    rank.bind("<Leave>", on_leave)

    coin = tk.Label(scrollable_frame, text="", bg="#121212", fg="white")
    coin.bind("<Enter>", on_enter)
    coin.bind("<Leave>", on_leave)

    price = tk.Label(scrollable_frame, text="", bg="#121212", fg="white")
    price.bind("<Enter>", on_enter)
    price.bind("<Leave>", on_leave)

    change = tk.Label(scrollable_frame, text="", bg="#121212", fg="white")
    change.bind("<Enter>", on_enter)
    change.bind("<Leave>", on_leave)

    icon.grid(row=i+1, column=0, padx=5)
    rank.grid(row=i+1, column=1)
    coin.grid(row=i+1, column=2, sticky="w", padx=5)
    price.grid(row=i+1, column=3, sticky="e", padx=5)
    change.grid(row=i+1, column=4)

    rows.append((icon, rank, coin, price, change))

button = tk.Button(
    button_frame,
    text="Başlat",
    command=refresh,
    bg="#1f1f1f",
    fg="white",
    relief="flat"
)
button.pack(pady=10)
window.mainloop()