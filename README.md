# UNIMAS Food Court Ordering System

A multi-file Python OOP project with a browser-based website. It uses only Python's standard library; Flask is not required.

## Run the website
1. Extract the project folder.
2. Install Python 3.10 or newer.
3. Open a terminal in this folder.
4. On Windows, double-click `start_website.bat`, or run `python main.py` (you can also use `py main.py`).
5. The default browser opens automatically at http://127.0.0.1:5050 after the server starts. If it does not, paste the address printed in the terminal into your browser. (If port 5050 is busy, the next free port is used and shown in the terminal.)
   - macOS/Linux: run `./start_website.sh` or `python3 main.py`.
   - Do not double-click `index.html` directly; the page needs the Python server to load the menu.
6. Keep the terminal/command window open while using the website. Stop the server with Ctrl+C.

## Files
- `main.py` — application entry point; starts the server and opens the browser.
- `start_website.bat` — Windows double-click launcher.
- `server.py` — local HTTP server and JSON endpoints.
- `models.py` — OOP classes and relationships.
- `exceptions.py` — custom base and child exceptions.
- `data.py` — six stalls and their individual menus.
- `index.html` — student website (menu, cart, checkout, order tracking).
- `staff.html` — staff page to mark orders as cooking / ready.
- `static/style.css` — website styling.
- `static/images/` — one food illustration (SVG) per stall.
- `static/app.js` — stall selection, cart and checkout interactions.

## Features
- Six selectable stalls, each with a picture and its own menu:
  1. **Cita Rasa** — ayam gepuk and nasi lemak
  2. **Sarawak Delight** — Sarawak dishes
  3. **Western** — burgers, chicken chop, pasta, steak
  4. **Nopal Kitchen** — Hainanese chicken rice
  5. **Warung Makan** — Indonesian food
  6. **Drinks & Refreshment** — all drinks (no other stall sells drinks)
- Add items from different stalls to one cart.
- Increase/decrease quantities and remove cart items.
- Cash payment with change calculation or QR reference entry.
- Receipt after successful payment.
- **Order tracking:** after paying, the student presses *Track this order* (or types the order ID / Student ID in the "Track your order" section). Each stall's part of the order shows *Order received → Cooking → Ready for pickup* and the page refreshes every 4 seconds. The last order is remembered in the browser.
- **Staff page:** open `http://127.0.0.1:5050/staff.html` (link in the footer), enter the staff PIN (default `1234`, change `STAFF_PIN` in `server.py`), then press *Start cooking* and *Mark ready* per stall. Students see the change on their tracking page.
- OOP Tour demonstrates requirements R1–R10.

## Assignment mapping
- R1: Multiple cooperating classes in `models.py`.
- R2: Constructors in every class and class counters in several classes.
- R3: Validated properties for item name, item price, customer name, order quantity and feedback rating.
- R4: `MenuItem` and `Payment` are abstract classes, each with two abstract methods.
- R5: `MenuItem -> Food -> SignatureFood`; additional subclasses include `Drink`, `CashPayment` and `QRPayment`; subclasses use `super()`.
- R6: OOP Tour calls the same `prepare()` method on different `FoodStall` objects.
- R7: `Customer.get_customer_count()` and `MenuItem.valid_price()` are used in OOP Tour.
- R8: `FoodCourtError` base exception with `ValidationError` and `AvailabilityError` children; `PaymentError` is an additional child.
- R9: Website/UI is separated from model classes.
- R10: Multiple `.py` files and `main.py`; each class has a docstring.

## Important notes
Orders are kept in memory, so they are cleared when the server is stopped. Keep the server running while students are ordering.

Prices and some menu items are sample data. Edit `data.py` to match the actual food court. QR payment only validates a transaction/reference ID; it does not connect to a bank or payment gateway. This is a local demonstration website, not a public hosted website. The assignment guide asks students to understand and declare AI assistance in Appendix C; use OOP Tour to study the concepts and be prepared to explain your code.
