"""Standard-library web server connecting Python OOP classes to the website."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import webbrowser
from urllib.parse import urlparse, parse_qs
import json
import inspect
import os
import re
import sys
from contextlib import contextmanager
from data import create_stalls, menu_as_dict
from models import (Customer, Order, CashPayment, QRPayment, Receipt, MenuItem, FoodStall, Staff, Food, SignatureFood,
                    Drink, MenuCategory, OrderItem, Admin, Payment, Feedback)
from exceptions import FoodCourtError, ValidationError, AvailabilityError, PaymentError

ROOT=Path(__file__).resolve().parent
STALLS=create_stalls()

# Orders are kept in memory while the server runs (they are cleared when the server stops).
ORDERS={}
ORDERS_LOCK=threading.Lock()
MAX_ORDERS=500
COUNTER_STAFF=Staff("ST01","Counter staff")
STAFF_PIN="1234"  # PIN for the staff page (staff.html). Change it before real use.

# Only these files/folders are served to the browser (Python source files stay private).
PUBLIC_FILES={"/index.html","/staff.html"}
PUBLIC_PREFIX="/static/"

class FoodCourtHandler(SimpleHTTPRequestHandler):
    """Handles website pages and JSON requests for menu, tour and checkout."""
    # Explicit MIME types: some Windows PCs map .css/.js wrongly, which makes browsers ignore them.
    extensions_map={**SimpleHTTPRequestHandler.extensions_map,
        "":"application/octet-stream",".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",
        ".js":"application/javascript; charset=utf-8",".json":"application/json; charset=utf-8",
        ".svg":"image/svg+xml",".png":"image/png",".jpg":"image/jpeg",".ico":"image/x-icon"}
    def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(ROOT),**kwargs)
    def end_headers(self):
        self.send_header("Cache-Control","no-store")  # always show the latest menu/images while developing
        super().end_headers()
    def log_message(self,format,*args):
        pass  # keep the terminal window clean for students
    def send_not_found(self):
        body=b"404 - Page not found"
        self.send_response(404); self.send_header("Content-Type","text/plain; charset=utf-8")
        self.send_header("Content-Length",str(len(body))); self.end_headers()
        if self.command!="HEAD": self.wfile.write(body)
    def send_json(self,payload,status=200):
        body=json.dumps(payload).encode("utf-8")
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def read_json(self):
        length=int(self.headers.get("Content-Length","0"))
        if length<=0 or length>100_000: raise ValidationError("Invalid request size.")
        payload=json.loads(self.rfile.read(length).decode("utf-8"))
        if not isinstance(payload,dict): raise ValidationError("Invalid request data.")
        return payload
    def check_staff(self):
        if self.headers.get("X-Staff-Pin","")!=STAFF_PIN: raise PermissionError("Wrong staff PIN.")
    def do_GET(self):
        url=urlparse(self.path); path=url.path; query=parse_qs(url.query)
        if path=="/api/menu": return self.send_json({"stalls":menu_as_dict(STALLS)})
        if path=="/api/tour": return self.send_json(run_oop_tour())
        if path=="/api/tour/demo":  # runs a small live demo of one requirement (R1-R10)
            return self.send_json(run_tour_demo((query.get("id",[""])[0]).strip().upper()))
        if path=="/api/order":  # student tracks one order by its order ID
            order_id=(query.get("id",[""])[0]).strip().upper()
            with ORDERS_LOCK: order=ORDERS.get(order_id)
            if order is None: return self.send_json({"error":"Order not found. Check the order ID on your receipt (the server may have been restarted)."},404)
            return self.send_json({"order":order.tracking()})
        if path=="/api/orders":  # student lists their orders by student ID
            sid=(query.get("student_id",[""])[0]).strip()
            with ORDERS_LOCK: found=[o.tracking() for o in ORDERS.values() if sid and o.customer.student_id==sid]
            return self.send_json({"orders":found[::-1]})
        if path=="/api/staff/orders":
            try: self.check_staff()
            except PermissionError as error: return self.send_json({"error":str(error)},403)
            with ORDERS_LOCK: found=[o.tracking() for o in ORDERS.values()]
            return self.send_json({"orders":found[::-1],"stalls":[{"id":s.stall_id,"name":s.name} for s in STALLS]})
        if path=="/favicon.ico": return self.send_response(204) or self.end_headers()
        if path in ("/","/index.html"): self.path="/index.html"
        elif path=="/staff.html": pass
        elif not path.startswith(PUBLIC_PREFIX) or ".." in path: return self.send_not_found()
        return super().do_GET()
    def do_POST(self):
        path=urlparse(self.path).path
        try:
            if path=="/api/checkout": return self.handle_checkout()
            if path=="/api/staff/update": return self.handle_staff_update()
            return self.send_json({"error":"Endpoint not found."},404)
        except PermissionError as error: return self.send_json({"error":str(error)},403)
        except (ValueError,TypeError,json.JSONDecodeError) as error: return self.send_json({"error":"Invalid request: "+str(error)},400)
        except FoodCourtError as error: return self.send_json({"error":str(error)},400)
        except Exception as error: return self.send_json({"error":"Unexpected server error: "+str(error)},500)
    def handle_staff_update(self):
        """Staff changes one stall's part of an order to Cooking or Ready."""
        self.check_staff(); payload=self.read_json()
        with ORDERS_LOCK:
            order=ORDERS.get(str(payload.get("order_id","")).upper())
            if order is None: raise ValidationError("Order not found.")
            status=payload.get("status"); stall_id=str(payload.get("stall_id",""))
            if status=="Cooking": COUNTER_STAFF.prepare_order(order,stall_id)
            elif status=="Ready": COUNTER_STAFF.mark_ready(order,stall_id)
            else: order.set_stall_status(stall_id,status)
            return self.send_json({"success":True,"order":order.tracking()})
    def handle_checkout(self):
        payload=self.read_json()
        if not isinstance(payload.get("items",[]),list): raise ValidationError("Invalid order data.")
        customer=Customer(str(payload.get("student_id","")),str(payload.get("name","")),str(payload.get("phone","")),str(payload.get("email","")))
        order=Order(customer)
        for selection in payload.get("items",[]):
            if not isinstance(selection,dict): raise ValidationError("Invalid cart item.")
            stall=next((s for s in STALLS if s.stall_id==selection.get("stall_id")),None)
            if stall is None: raise ValidationError("Selected stall does not exist.")
            item=stall.find_item(selection.get("item_id"))
            if item is None: raise ValidationError("Selected menu item does not exist.")
            quantity=selection.get("quantity")
            if isinstance(quantity,bool) or not isinstance(quantity,int): raise ValidationError("Quantity must be a whole number.")
            order.add_item(item,quantity,stall.name,stall.stall_id)
        if not order.items: raise ValidationError("Your cart is empty.")
        method=payload.get("payment_method")
        payment=CashPayment(order.total) if method=="cash" else QRPayment(order.total) if method=="qr" else None
        if payment is None: raise PaymentError("Choose cash or QR payment.")
        result=payment.process_payment(payload.get("payment_details")); order.refresh_status()  # "Order received"
        customer.order_history.append(order)
        with ORDERS_LOCK:
            ORDERS[order.order_id]=order
            while len(ORDERS)>MAX_ORDERS: ORDERS.pop(next(iter(ORDERS)))
        return self.send_json({"success":True,"receipt":Receipt(order,result).generate()})

# ===================== OOP TOUR (requirements R1 - R10) =====================
# The tour finds the real lines of code that prove each requirement (using Python's inspect module)
# and can run a small live demo for each one. The website shows them when you click R1 ... R10.
TOUR_CLASSES=[MenuItem,Food,SignatureFood,Drink,MenuCategory,FoodStall,Customer,OrderItem,Order,
              Staff,Admin,Payment,CashPayment,QRPayment,Receipt,Feedback]
EXCEPTION_CLASSES=[FoodCourtError,ValidationError,AvailabilityError,PaymentError]

def _label(path):
    """Short file name for display (notebook cells have no real file name)."""
    name=os.path.basename(path or "")
    return "this notebook cell" if (not name or name.startswith("<") or re.fullmatch(r"\d+\.py",name)) else name

def _source_lines(obj):
    """Return (source lines, first line number, file name) of a class/function.
    Classes pasted into a Jupyter cell have no module file, so we find them through one of their methods."""
    try:
        lines,start=inspect.getsourcelines(obj); return lines,start,inspect.getsourcefile(obj)
    except (OSError,TypeError): pass
    if inspect.isclass(obj):
        import linecache
        for value in vars(obj).values():
            func=getattr(value,"fget",None) or getattr(value,"__func__",None) or value
            code=getattr(func,"__code__",None)
            if code is None: continue
            all_lines=linecache.getlines(code.co_filename)
            for index,text in enumerate(all_lines):
                if re.match(rf"class {obj.__name__}\b",text):
                    end=index+1
                    while end<len(all_lines) and (not all_lines[end].strip() or all_lines[end][0] in " \t#"): end+=1
                    return all_lines[index:end],index+1,code.co_filename
            break
    raise OSError("source not available")

def _file_label(obj):
    """File name that holds a class or function."""
    try: return _label(_source_lines(obj)[2])
    except OSError: return "unknown file"

def _where(obj,pattern,note="",limit=3):
    """Find the lines inside obj's source code that match a pattern -> file, line number and code."""
    try: lines,start,path=_source_lines(obj)
    except OSError: return []
    fname=_label(path); hits=[]
    for offset,text in enumerate(lines):
        if re.search(pattern,text):
            code=text.rstrip()
            if text.strip().startswith("@") and offset+1<len(lines): code+="   ->   "+lines[offset+1].strip()  # decorator + the method it decorates
            hits.append({"file":fname,"line":start+offset,"code":code[:200],"note":note})
            if len(hits)>=limit: break
    return hits

def _read_project_file(path):
    """Read a website/project file (from the embedded assets in the single-file edition, else from disk)."""
    assets=globals().get("ASSETS")
    if assets and "/"+path in assets: return assets["/"+path][0]
    try:
        from pathlib import Path
        return (Path(__file__).resolve().parent/path).read_text(encoding="utf-8")
    except Exception: return ""

def _where_file(path,pattern,note="",limit=2):
    """Same as _where, but for non-class files such as index.html, static/app.js or main.py."""
    hits=[]
    for number,text in enumerate(_read_project_file(path).splitlines(),1):
        if re.search(pattern,text):
            hits.append({"file":path,"line":number,"code":text.strip()[:170],"note":note})
            if len(hits)>=limit: break
    return hits

def _is_multi_file(): return FoodStall.__module__!=FoodCourtError.__module__

@contextmanager
def _keep_counters():
    """Demos create temporary objects; put the visible class counters back afterwards."""
    saved=(MenuItem.item_count,FoodStall.stall_count,Customer.customer_count)
    try: yield
    finally: MenuItem.item_count,FoodStall.stall_count,Customer.customer_count=saved

def _ok(text): return {"kind":"ok","text":text}
def _bad(text): return {"kind":"err","text":text}
def _info(text): return {"kind":"info","text":text}

def build_tour_items():
    """Return R1-R10: title, explanation and the exact code lines that satisfy each requirement."""
    ev={}
    ev["R1"]=[h for c in TOUR_CLASSES for h in _where(c,r"^class ",f"class {c.__name__}",1)]
    ev["R2"]=([h for c in (MenuItem,FoodStall,Customer,Order) for h in _where(c,r"def __init__",f"constructor of {c.__name__}",1)]
        +_where(MenuItem,"item_count","class attribute counting menu items",2)+_where(FoodStall,"stall_count","class attribute counting stalls",2)
        +_where(Customer,"customer_count","class attribute counting customers",2)+_where(Order,"order_count","class attribute counting orders",2))
    ev["R3"]=([h for c in (MenuItem,Customer,OrderItem,Feedback) for h in _where(c,r"\.setter",f"validated setter in {c.__name__}",2 if c is MenuItem else 1)]
        +_where(MenuItem,r"self\._price","value stored in a private attribute",1)+_where(MenuItem,"raise ValidationError","invalid value is rejected",2)
        +_where(Feedback,"raise ValidationError","rating must be 1 to 5",1))
    ev["R4"]=(_where(MenuItem,r"^class ","abstract parent class (uses ABC)",1)+_where(MenuItem,"@abstractmethod","abstract method (no body)",2)
        +_where(Payment,r"^class ","abstract parent class (uses ABC)",1)+_where(Payment,"@abstractmethod","abstract method (no body)",2))
    ev["R5"]=([h for c in (Food,SignatureFood,Drink,CashPayment,QRPayment,Admin) for h in _where(c,r"^class ",f"{c.__name__} inherits from {c.__bases__[0].__name__}",1)]
        +_where(Food,r"super\(\)","super() calls the parent constructor",1)+_where(SignatureFood,r"super\(\)","super() reuses the parent's code",2)
        +_where(Drink,r"super\(\)","super() calls the parent constructor",1)+_where(CashPayment,r"super\(\)","super() calls the parent constructor",1))
    ev["R6"]=(_where(MenuItem,"def display_details","same method name in the parent",1)+_where(Food,"def display_details","Food version",1)
        +_where(SignatureFood,"def display_details","SignatureFood version",1)+_where(Drink,"def display_details","Drink version",1)
        +_where(CashPayment,"def process_payment","cash version",1)+_where(QRPayment,"def process_payment","QR version",1)
        +_where(FoodStall,r"def prepare\b","called on different stall objects",1))
    ev["R7"]=(_where(Customer,r"@classmethod|def get_customer_count","class method (receives cls)",2)+_where(MenuItem,r"@staticmethod|def valid_price","static method (no self / cls)",2)
        +_where(Customer,r"@staticmethod|def validate_student_id","static method (no self / cls)",2))
    ev["R8"]=([h for c in EXCEPTION_CLASSES for h in _where(c,r"^class ",f"{c.__name__}"+("" if c is FoodCourtError else " is a child of FoodCourtError"),1)]
        +_where(MenuItem,"raise ValidationError","ValidationError raised",1)+_where(OrderItem,"raise AvailabilityError","AvailabilityError raised",1)
        +_where(CashPayment,"raise PaymentError","PaymentError raised",1)+_where(FoodCourtHandler,"except FoodCourtError","one handler catches every child exception",1))
    ev["R9"]=(_where(MenuItem,r"^class ","OOP model code: no HTML or web code here",1)+_where(FoodCourtHandler,r"^class ","server layer connects model and website",1)
        +_where(menu_as_dict,"def menu_as_dict","turns model objects into JSON for the page",1)
        +_where_file("index.html",'id="stallGrid"',"HTML page (user interface)",1)+_where_file("static/app.js",r"fetch\('/api/menu'\)","browser asks the server for the menu",1)
        +_where_file("static/style.css",r"^\.item-photo\{","CSS styling",1))
    ev["R10"]=([h for c in TOUR_CLASSES+EXCEPTION_CLASSES for h in _where(c,r'^\s+"""',f"docstring of {c.__name__}",1)]
        +_where_file("main.py",r"start_server","entry point file main.py",2)
        +_where(sys.modules[__name__],r"^from (models|data|exceptions) import","imports from another .py file",3))
    info=[("R1","Classes and objects",f"{len(TOUR_CLASSES)} cooperating classes create objects: a Customer places an Order made of OrderItems, each pointing to a MenuItem sold by a FoodStall; a Payment settles it and a Receipt is produced."),
     ("R2","Constructors and class attributes","Every class has __init__. Class attributes such as MenuItem.item_count, FoodStall.stall_count and Customer.customer_count are shared by all objects and go up each time a constructor runs."),
     ("R3","Encapsulation and validation","Data like _name, _price, _quantity and _rating is private. @property setters reject invalid values (negative price, empty name, quantity 0, rating outside 1-5) with a ValidationError."),
     ("R4","Abstraction","MenuItem and Payment are abstract classes (they inherit ABC). Each declares two @abstractmethod methods, so nobody can create a plain MenuItem or Payment; subclasses must fill in the details."),
     ("R5","Inheritance","MenuItem -> Food -> SignatureFood is a three-level chain. Drink, CashPayment, QRPayment and Admin are also subclasses, and they call super() to reuse their parent's code."),
     ("R6","Polymorphism","The same method name behaves differently depending on the object: display_details() on Food, SignatureFood and Drink, process_payment() on CashPayment and QRPayment, and prepare() on different FoodStall objects."),
     ("R7","Class and static methods","Customer.get_customer_count() is a @classmethod (works on the class). MenuItem.valid_price() and Customer.validate_student_id() are @staticmethod helpers that need no object."),
     ("R8","Custom exceptions","FoodCourtError is the base exception. ValidationError, AvailabilityError and PaymentError are its children, so the server can catch all of them with a single except FoodCourtError."),
     ("R9","Menu separate from classes","The website (index.html, static/app.js, static/style.css) is separate from the OOP model classes. Only menu_as_dict() converts model objects into JSON for the browser."),
     ("R10","Multiple Python files",("The project is split into main.py, server.py, models.py, exceptions.py and data.py, and every class has a docstring." if _is_multi_file()
        else "This single-file edition keeps every part in one file (PART 1-6). The zip edition splits it into main.py, server.py, models.py, exceptions.py and data.py. Every class has a docstring."))]
    items=[]
    for rid,title,summary in info:
        items.append({"id":rid,"title":title,"summary":summary,"evidence":ev[rid],"has_demo":rid in TOUR_DEMOS,
                      "tag":f"[{rid}] {title}","text":summary})
    return items

def run_oop_tour():
    """Data for the interactive OOP Tour on the website."""
    return {"title":"UNIMAS Food Court - OOP Tour","multi_file":_is_multi_file(),"items":build_tour_items()}

# ---------- live demos: each one really runs the Python classes ----------
def demo_r1():
    stall=STALLS[0]; item=stall.find_item("S1F1")
    with _keep_counters():
        customer=Customer("DEMO01","Demo Student"); order=Order(customer); order.add_item(item,2,stall.name,stall.stall_id)
        payment=CashPayment(order.total); result=payment.process_payment("50"); receipt=Receipt(order,result).generate()
    return [_info("Objects from different classes, working together:"),
        _ok(f"FoodStall -> {stall.name} (holds {len(stall.categories)} MenuCategory objects)"),
        _ok(f"{type(item).__name__} -> {item.name}, RM{item.price:.2f}"),
        _ok(f"Customer -> {customer.name} ({customer.student_id})"),
        _ok(f"Order -> {order.order_id}: {len(order.items)} OrderItem, total RM{order.total:.2f}"),
        _ok(f"{type(payment).__name__} -> paid RM50.00, change RM{result['change']:.2f}"),
        _ok(f"Receipt -> {receipt['receipt_id']}")]

def demo_r2():
    with _keep_counters():
        before=(MenuItem.item_count,FoodStall.stall_count,Customer.customer_count)
        Food("DEMO","Demo Noodles",6); FoodStall("DEMO","Demo Stall","demo",[]); Customer("DEMO02","Demo")
        after=(MenuItem.item_count,FoodStall.stall_count,Customer.customer_count)
    return [_info("Each constructor (__init__) ran and raised the shared class counter by 1:"),
        _ok(f"Food(...)      -> MenuItem.item_count {before[0]} -> {after[0]}"),
        _ok(f"FoodStall(...) -> FoodStall.stall_count {before[1]} -> {after[1]}"),
        _ok(f"Customer(...)  -> Customer.customer_count {before[2]} -> {after[2]}"),
        _info("(The counters are put back after the demo, so the real numbers stay correct.)")]

def demo_r3():
    food=Food("D1","Demo Rice",5); out=[_info("Trying to break the objects with bad values:")]
    tests=[("food.price = -3",lambda: setattr(food,"price",-3)),("food.name = ''",lambda: setattr(food,"name","")),
           ("OrderItem(food, 0, 'Stall')",lambda: OrderItem(food,0,"Stall")),("Feedback(9, 'great!')",lambda: Feedback(9,"great!")),
           ("Customer('1', 'Ali')",lambda: Customer("1","Ali"))]
    for label,fn in tests:
        try: fn(); out.append(_ok(f"{label} -> accepted"))
        except ValidationError as error: out.append(_bad(f"{label} -> ValidationError: {error}"))
    food.price=6.5
    out.append(_ok(f"food.price = 6.5 -> accepted; stored privately in food._price = {food._price}"))
    return out

def demo_r4():
    out=[_info("Abstract classes cannot be created directly:")]
    for cls,args in ((MenuItem,("A","Name",1)),(Payment,(5,))):
        try: cls(*args); out.append(_ok(f"{cls.__name__}(...) -> created"))
        except TypeError as error: out.append(_bad(f"{cls.__name__}(...) -> TypeError: {error}"))
    out.append(_info(f"MenuItem abstract methods: {', '.join(sorted(MenuItem.__abstractmethods__))}"))
    out.append(_info(f"Payment abstract methods:  {', '.join(sorted(Payment.__abstractmethods__))}"))
    out.append(_ok(f"Concrete subclasses work: {type(Food('D','Demo',5)).__name__}, {type(CashPayment(5)).__name__}"))
    return out

def demo_r5():
    chain=" -> ".join(c.__name__ for c in reversed(SignatureFood.__mro__) if c in TOUR_CLASSES)
    special=SignatureFood("D2","Demo Special",9)
    return [_info("Inheritance chain (parent -> child):"),_ok(chain),
        _ok(f"isinstance(special, MenuItem) -> {isinstance(special,MenuItem)}"),
        _ok(f"issubclass(Drink, MenuItem) -> {issubclass(Drink,MenuItem)}; issubclass(CashPayment, Payment) -> {issubclass(CashPayment,Payment)}"),
        _info("SignatureFood.display_details() calls super() to reuse Food's text, then adds a star:"),
        _ok(special.display_details())]

def demo_r6():
    out=[_info("Same method name, different behaviour depending on the object:")]
    for item in (Food("D1","Nasi Lemak",6),SignatureFood("D2","Ayam Gepuk",9),Drink("D3","Teh Ais",3)):
        out.append(_ok(f"{type(item).__name__}.display_details() -> {item.display_details()}"))
    for payment,detail in ((CashPayment(10),"20"),(QRPayment(10),"TXN-DEMO")):
        out.append(_ok(f"{type(payment).__name__}.process_payment({detail!r}) -> {payment.process_payment(detail)}"))
    for stall in (STALLS[0],STALLS[2],STALLS[5]): out.append(_ok(f"FoodStall.prepare() -> {stall.prepare()}"))
    return out

def demo_r7():
    with _keep_counters():
        before=Customer.get_customer_count(); Customer("DEMO07","Demo"); after=Customer.get_customer_count()
    out=[_info("Class method - called on the class itself, no object needed:"),
         _ok(f"Customer.get_customer_count() -> {before}, then {after} after creating one Customer"),
         _info("Static methods - helper functions that live inside the class:")]
    for value in (3.5,-1,0,"abc"):
        ok=MenuItem.valid_price(value); out.append((_ok if ok else _bad)(f"MenuItem.valid_price({value!r}) -> {ok}"))
    for sid in ("AB","S1001"):
        ok=Customer.validate_student_id(sid); out.append((_ok if ok else _bad)(f"Customer.validate_student_id({sid!r}) -> {ok}"))
    return out

def demo_r8():
    out=[_info("Exception family tree (child -> parent):")]
    for exc in (ValidationError,AvailabilityError,PaymentError): out.append(_ok(" -> ".join(c.__name__ for c in exc.__mro__[:3])))
    out.append(_info("Real mistakes, all caught with one 'except FoodCourtError':"))
    tests=[("price of -1",lambda: Food("D","X",-1)),("unavailable item",lambda: OrderItem(Food("D","Sold out",5,available=False),1,"Stall")),
           ("not enough cash",lambda: CashPayment(10).process_payment("5"))]
    for label,fn in tests:
        try: fn()
        except FoodCourtError as error: out.append(_ok(f"{label} -> caught as FoodCourtError (really {type(error).__name__}): {error}"))
    return out

def demo_r9():
    stall=STALLS[0]; item=stall.find_item("S1F1"); data=menu_as_dict([stall])[0]["categories"][0]["items"][0]
    return [_info("How a model object reaches the screen:"),
        _ok(f"1. OOP object (models): {type(item).__name__} name={item.name!r}, price={item.price}"),
        _ok("2. menu_as_dict() turns it into JSON: "+json.dumps({k:data[k] for k in ("id","name","price","type")})),
        _ok("3. The browser (static/app.js) fetches /api/menu and draws the menu card"),
        _info("The model classes contain no HTML, and the web files contain no OOP model code.")]

def demo_r10():
    classes=TOUR_CLASSES+EXCEPTION_CLASSES; missing=[c.__name__ for c in classes if not inspect.getdoc(c)]
    files={}
    for obj in (FoodCourtError,FoodStall,create_stalls,FoodCourtHandler):
        files.setdefault(_file_label(obj),[]).append(obj.__name__)
    out=[_info("Where the code lives:")]+[_ok(f"{f} holds: {', '.join(names)}") for f,names in files.items()]
    if _read_project_file("main.py"): out.append(_ok("main.py holds the program entry point"))
    if not _is_multi_file(): out.append(_info("Single-file edition: everything is in this one file (PART 1-6). The zip edition uses 5 .py files."))
    out.append(_ok(f"{len(classes)} classes checked - classes without a docstring: {', '.join(missing) or 'none'}"))
    return out

TOUR_DEMOS={"R1":demo_r1,"R2":demo_r2,"R3":demo_r3,"R4":demo_r4,"R5":demo_r5,"R6":demo_r6,"R7":demo_r7,"R8":demo_r8,"R9":demo_r9,"R10":demo_r10}

def run_tour_demo(rid):
    """Run the live demo for one requirement and return its output lines."""
    demo=TOUR_DEMOS.get(rid)
    if demo is None: return {"id":rid,"lines":[_bad("Unknown requirement.")]}
    try: return {"id":rid,"lines":demo()}
    except Exception as error: return {"id":rid,"lines":[_bad(f"Demo error: {error}")]}

def create_server(host,port):
    """Try the requested port first, then the next ones, so the site still opens if 5050 is busy."""
    last_error=None
    for candidate in range(port,port+20):
        try: return ThreadingHTTPServer((host,candidate),FoodCourtHandler)
        except OSError as error: last_error=error
    raise last_error

def start_server(host="127.0.0.1", port=5050, open_browser=True):
    """Start the local website server and optionally open the default browser."""
    try:
        httpd = create_server(host, port)
    except OSError as error:
        print(f"Could not start the website server: {error}")
        input("Press Enter to close...")
        return
    browser_host = "127.0.0.1" if host in ("0.0.0.0", "") else host
    url = f"http://{browser_host}:{httpd.server_address[1]}"
    print("=" * 56)
    print(" UNIMAS Food Court website is running")
    print(f" Open this address in your browser:  {url}")
    print(" Keep this window open. Press Ctrl+C to stop.")
    print("=" * 56)
    if open_browser:
        # Give the server a moment to start listening before opening the page.
        threading.Timer(1.0, lambda: webbrowser.open(url, new=2)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        httpd.server_close()
