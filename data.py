"""Menu data for the six UNIMAS food court stalls.

Every drink is sold at stall S6 (Drinks & Refreshment); the other stalls sell food only.
Prices are sample data in Malaysian Ringgit (RM) - edit them to match the real stalls.
"""
from models import FoodStall, MenuCategory, Food, SignatureFood, Drink

# Item tuple: (item_id, name, price, kind, sub-type shown on the menu card, emoji icon)
# kind is "signature", "food" or "drink".
STALL_SPECS = [
    {
        "id": "S1", "name": "Cita Rasa", "icon": "🍗",
        "description": "Ayam gepuk (smashed fried chicken with fiery sambal) and nasi lemak",
        "image": "static/images/cita-rasa.svg",
        "categories": [
            ("Ayam Gepuk", [
                ("S1F1", "Ayam Gepuk", 9, "signature", "Smashed chicken & rice", "🍗"),
                ("S1F2", "Ayam Gepuk Special", 12, "food", "With extra sambal & egg", "🍗"),
            ]),
            ("Nasi Lemak", [
                ("S1F7", "Nasi Lemak", 6, "food", "Coconut rice, sambal, egg, anchovies", "🍚"),
                ("S1F8", "Nasi Lemak Ayam", 9, "food", "Nasi lemak with fried chicken", "🍗"),
            ]),
            ("Sides", [
                ("S1F3", "Tempe Goreng", 3, "food", "Fried tempeh", "🟫"),
                ("S1F4", "Tahu Goreng", 3, "food", "Fried tofu", "🟨"),
                ("S1F5", "Nasi Putih", 2, "food", "Plain rice", "🍚"),
                ("S1F6", "Extra Sambal", 1, "food", "Spicy chilli paste", "🌶️"),
            ]),
        ],
    },
    {
        "id": "S2", "name": "Sarawak Delight", "icon": "🍜",
        "description": "Authentic Sarawak dishes, from laksa to ayam pansuh",
        "image": "static/images/sarawak-delight.svg",
        "categories": [
            ("Noodles", [
                ("S2F1", "Laksa Sarawak", 8, "signature", "Spicy prawn noodle soup", "🍜"),
                ("S2F2", "Kolo Mee", 7, "food", "Dry tossed noodles", "🍝"),
                ("S2F3", "Mee Sup", 7, "food", "Noodle soup", "🍲"),
            ]),
            ("Mains", [
                ("S2F4", "Ayam Pansuh", 12, "food", "Chicken cooked in bamboo", "🍗"),
                ("S2F5", "Umai", 10, "food", "Fresh raw fish salad", "🥗"),
                ("S2F6", "Midin Belacan", 8, "food", "Jungle fern stir-fry", "🥬"),
            ]),
            ("Snacks & Desserts", [
                ("S2F7", "Linut", 5, "food", "Sago porridge", "🥣"),
                ("S2F8", "Kek Lapis Sarawak", 4, "food", "Layer cake slice", "🍰"),
            ]),
        ],
    },
    {
        "id": "S3", "name": "Western", "icon": "🍔",
        "description": "Burgers, chicken chop, pasta and other western favourites",
        "image": "static/images/western.svg",
        "categories": [
            ("Burgers", [
                ("S3F1", "Beef Burger", 9, "signature", "Beef patty, cheese & fries", "🍔"),
                ("S3F2", "Chicken Burger", 8, "food", "Crispy chicken & fries", "🍔"),
            ]),
            ("Mains", [
                ("S3F3", "Chicken Chop", 12, "food", "Grilled chicken, fries & coleslaw", "🍗"),
                ("S3F4", "Fish & Chips", 12, "food", "Battered fish & fries", "🐟"),
                ("S3F5", "Sirloin Steak", 20, "food", "Beef steak with black pepper sauce", "🥩"),
            ]),
            ("Pasta", [
                ("S3F6", "Spaghetti Bolognese", 10, "food", "Minced beef tomato sauce", "🍝"),
                ("S3F7", "Chicken Carbonara", 10, "food", "Creamy pasta with chicken", "🍝"),
            ]),
            ("Sides", [
                ("S3F8", "French Fries", 5, "food", "Crispy golden fries", "🍟"),
                ("S3F9", "Coleslaw", 3, "food", "Creamy cabbage salad", "🥗"),
                ("S3F10", "Garlic Bread", 4, "food", "Toasted garlic butter bread", "🥖"),
            ]),
        ],
    },
    {
        "id": "S4", "name": "Nopal Kitchen", "icon": "🍚",
        "description": "Hainanese chicken rice - tender chicken with fragrant rice",
        "image": "static/images/nopal-kitchen.svg",
        "categories": [
            ("Chicken Rice", [
                ("S4F1", "Hainanese Chicken Rice", 8, "signature", "Steamed chicken with fragrant rice", "🍚"),
                ("S4F2", "Roasted Chicken Rice", 8.5, "food", "Roasted chicken with fragrant rice", "🍗"),
                ("S4F3", "Chicken Rice Set", 10, "food", "Chicken rice with soup", "🍱"),
                ("S4F4", "Chicken Drumstick Rice", 9, "food", "Drumstick with fragrant rice", "🍗"),
            ]),
            ("Sides", [
                ("S4F5", "Chicken Soup", 3, "food", "Clear chicken soup", "🥣"),
                ("S4F6", "Extra Rice", 2, "food", "Fragrant chicken rice", "🍚"),
                ("S4F7", "Extra Chicken", 4, "food", "More sliced chicken", "🍗"),
            ]),
        ],
    },
    {
        "id": "S5", "name": "Warung Makan", "icon": "🍛",
        "description": "Indonesian favourites - nasi goreng, soto, satay and more",
        "image": "static/images/warung-makan.svg",
        "categories": [
            ("Rice & Noodles", [
                ("S5F1", "Nasi Goreng Indonesia", 8, "signature", "Fried rice with fried egg", "🍛"),
                ("S5F2", "Mie Goreng Jawa", 8, "food", "Javanese fried noodles", "🍝"),
                ("S5F3", "Ayam Penyet", 10, "food", "Smashed fried chicken with rice", "🍗"),
                ("S5F4", "Rendang Sapi", 11, "food", "Beef rendang with rice", "🥘"),
            ]),
            ("Soups & Snacks", [
                ("S5F5", "Soto Ayam", 8, "food", "Indonesian chicken soup", "🍲"),
                ("S5F6", "Bakso", 8, "food", "Meatball soup", "🍲"),
                ("S5F7", "Gado-Gado", 7, "food", "Vegetables in peanut sauce", "🥗"),
                ("S5F8", "Sate Ayam", 9, "food", "Chicken satay with peanut sauce", "🍢"),
                ("S5F9", "Tempe Mendoan", 4, "food", "Battered fried tempeh", "🟫"),
            ]),
        ],
    },
    {
        "id": "S6", "name": "Drinks & Refreshment", "icon": "🧋",
        "description": "Every drink in the food court - iced, hot and fresh",
        "image": "static/images/drinks-refreshment.svg",
        "categories": [
            ("Cold Drinks", [
                ("S6D1", "Sirap Ais", 2, "drink", "Cold drink", "🥤"),
                ("S6D2", "Teh Ais", 3, "drink", "Cold drink", "🧋"),
                ("S6D3", "Kopi Ais", 3, "drink", "Cold drink", "🧋"),
                ("S6D4", "Milo Ais", 4, "drink", "Cold drink", "🥤"),
                ("S6D5", "Bandung Ais", 3, "drink", "Cold drink", "🥤"),
            ]),
            ("Hot Drinks", [
                ("S6D6", "Teh Tarik", 3, "drink", "Hot drink", "🍵"),
                ("S6D7", "Kopi O", 2.5, "drink", "Hot drink", "☕"),
                ("S6D8", "Milo Panas", 3.5, "drink", "Hot drink", "☕"),
            ]),
            ("Juices & Refreshments", [
                ("S6D9", "Orange Juice", 5, "drink", "Fresh juice", "🍊"),
                ("S6D10", "Lemon Tea Ice", 4, "drink", "Refreshing drink", "🍋"),
                ("S6D11", "Air Kelapa", 5, "drink", "Fresh coconut water", "🥥"),
                ("S6D12", "Soya Bean", 3, "drink", "Soy milk", "🥛"),
                ("S6D13", "Mineral Water", 1.5, "drink", "Bottled water", "💧"),
            ]),
        ],
    },
]


# Real photos for menu items: item_id -> picture file. Items without a photo show their emoji icon.
# To add a photo: put the .jpg in static/images/menu/ and add a line here.
PHOTOS = {
    "S1F1": "static/images/menu/s1f1.jpg",  # Ayam Gepuk
    "S1F2": "static/images/menu/s1f2.jpg",  # Ayam Gepuk Special
    "S1F3": "static/images/menu/s1f3.jpg",  # Tempe Goreng
    "S1F4": "static/images/menu/s1f4.jpg",  # Tahu Goreng
    "S1F5": "static/images/menu/s1f5.jpg",  # Nasi Putih
    "S1F6": "static/images/menu/s1f6.jpg",  # Extra Sambal
    "S1F7": "static/images/menu/s1f7.jpg",  # Nasi Lemak
    "S1F8": "static/images/menu/s1f8.jpg",  # Nasi Lemak Ayam
    "S2F1": "static/images/menu/s2f1.jpg",  # Laksa Sarawak
    "S2F2": "static/images/menu/s2f2.jpg",  # Kolo Mee
    "S2F3": "static/images/menu/s2f3.jpg",  # Mee Sup
    "S2F4": "static/images/menu/s2f4.jpg",  # Ayam Pansuh
    "S2F5": "static/images/menu/s2f5.jpg",  # Umai
    "S2F6": "static/images/menu/s2f6.jpg",  # Midin Belacan
    "S2F7": "static/images/menu/s2f7.jpg",  # Linut
    "S2F8": "static/images/menu/s2f8.jpg",  # Kek Lapis Sarawak
    "S3F1": "static/images/menu/s3f1.jpg",  # Beef Burger
    "S3F2": "static/images/menu/s3f2.jpg",  # Chicken Burger
    "S3F3": "static/images/menu/s3f3.jpg",  # Chicken Chop
    "S3F4": "static/images/menu/s3f4.jpg",  # Fish & Chips
    "S3F5": "static/images/menu/s3f5.jpg",  # Sirloin Steak
    "S3F6": "static/images/menu/s3f6.jpg",  # Spaghetti Bolognese
    "S3F7": "static/images/menu/s3f7.jpg",  # Chicken Carbonara
    "S3F8": "static/images/menu/s3f8.jpg",  # French Fries
    "S3F9": "static/images/menu/s3f9.jpg",  # Coleslaw
    "S3F10": "static/images/menu/s3f10.jpg",  # Garlic Bread
    "S4F1": "static/images/menu/s4f1.jpg",  # Hainanese Chicken Rice
    "S4F2": "static/images/menu/s4f2.jpg",  # Roasted Chicken Rice
    "S4F3": "static/images/menu/s4f3.jpg",  # Chicken Rice Set
    "S4F4": "static/images/menu/s4f4.jpg",  # Chicken Drumstick Rice
    "S4F5": "static/images/menu/s4f5.jpg",  # Chicken Soup
    "S4F6": "static/images/menu/s4f6.jpg",  # Extra Rice
    "S4F7": "static/images/menu/s4f7.jpg",  # Extra Chicken
    "S5F1": "static/images/menu/s5f1.jpg",  # Nasi Goreng Indonesia
    "S5F2": "static/images/menu/s5f2.jpg",  # Mie Goreng Jawa
    "S5F3": "static/images/menu/s5f3.jpg",  # Ayam Penyet
    "S5F4": "static/images/menu/s5f4.jpg",  # Rendang Sapi
    "S5F5": "static/images/menu/s5f5.jpg",  # Soto Ayam
    "S5F6": "static/images/menu/s5f6.jpg",  # Bakso
    "S5F7": "static/images/menu/s5f7.jpg",  # Gado-Gado
    "S5F8": "static/images/menu/s5f8.jpg",  # Sate Ayam
    "S5F9": "static/images/menu/s5f9.jpg",  # Tempe Mendoan
    "S6D1": "static/images/menu/s6d1.jpg",  # Sirap Ais
    "S6D2": "static/images/menu/s6d2.jpg",  # Teh Ais
    "S6D3": "static/images/menu/s6d3.jpg",  # Kopi Ais
    "S6D4": "static/images/menu/s6d4.jpg",  # Milo Ais
    "S6D5": "static/images/menu/s6d5.jpg",  # Bandung Ais
    "S6D6": "static/images/menu/s6d6.jpg",  # Teh Tarik
    "S6D7": "static/images/menu/s6d7.jpg",  # Kopi O
    "S6D8": "static/images/menu/s6d8.jpg",  # Milo Panas
    "S6D9": "static/images/menu/s6d9.jpg",  # Orange Juice
    "S6D10": "static/images/menu/s6d10.jpg",  # Lemon Tea Ice
    "S6D11": "static/images/menu/s6d11.jpg",  # Air Kelapa
    "S6D12": "static/images/menu/s6d12.jpg",  # Soya Bean
    "S6D13": "static/images/menu/s6d13.jpg",  # Mineral Water
}


def create_stalls():
    """Create the six stalls, each with its own menu categories and items."""
    stalls = []
    for spec in STALL_SPECS:
        categories = []
        for number, (category_name, item_specs) in enumerate(spec["categories"], 1):
            category = MenuCategory(f"{spec['id']}C{number}", category_name)
            for item_id, name, price, kind, subtype, icon in item_specs:
                if kind == "signature":
                    item = SignatureFood(item_id, name, price, subtype, icon=icon)
                elif kind == "drink":
                    item = Drink(item_id, name, price, subtype, icon=icon)
                else:
                    item = Food(item_id, name, price, subtype, icon=icon)
                category.add_item(item)
            categories.append(category)
        stalls.append(FoodStall(spec["id"], spec["name"], spec["description"], categories,
                                image=spec["image"], icon=spec["icon"]))
    return stalls


def menu_as_dict(stalls):
    """Convert stall objects into JSON-friendly website data."""
    return [
        {
            "id": s.stall_id, "name": s.name, "description": s.description,
            "image": s.image, "icon": s.icon,
            "categories": [
                {"name": c.name, "items": [
                    {"id": i.item_id, "name": i.name, "price": i.price, "type": i.get_item_type(),
                     "details": i.display_details(), "available": i.available, "icon": i.icon,
                     "subtype": getattr(i, "food_type", None) or getattr(i, "drink_type", ""),
                     "signature": isinstance(i, SignatureFood), "photo": PHOTOS.get(i.item_id, "")}
                    for i in c.items]}
                for c in s.categories],
        }
        for s in stalls
    ]
