import os
import pandas as pd
from flask import Flask, render_template, session, redirect, url_for

# 1. SETUP
app = Flask(__name__, template_folder='../templates')
app.secret_key = 'noors_secret_boutique_key'
# This tells Flask to look for templates in the correct folder relative to the API


# This tells Flask the templates are in the parent folder





# STEP 1: YOUR PRODUCT DATA
products = pd.DataFrame([
    ['LIP1', 'Red Lipstick', 24.99, 'lipstick', 'https://ak.picdn.net/shutterstock/videos/1106495333/thumb/1.jpg'],
    ['LIP2', 'Pink Lipstick', 24.99, 'lipstick', 'https://static.vecteezy.com/system/resources/previews/026/446/348/non_2x/shiny-pink-lipstick-adds-elegance-to-women-glamourous-fashion-collection-generated-by-ai-free-photo.jpg'],
    ['FND1', 'Light Foundation', 39.99, 'foundation', 'https://png.pngtree.com/png-clipart/20230425/original/pngtree-liquid-foundation-makeup-beauty-splash-png-image_9099958.png'],
    ['FND2', 'Dark Foundation', 39.99, 'foundation', 'https://img.freepik.com/premium-photo/elegant-still-life-composition-featuring-corrective-creams_535844-9662.jpg'],
    ['MAS1', 'Black Mascara', 19.99, 'mascara', 'https://coloru.com/wp-content/uploads/2023/06/YN_LUX_MASC_BLK.jpeg'],
    ['MAS2', 'Brown Mascara', 19.99, 'mascara', 'https://cdn.shopify.com/s/files/1/0011/0926/2454/products/444005BurgundyMiniMascaraSwatch_1024x.jpg?v=1662754250'],
    ['EYE1', 'Black Eyeliner', 14.99, 'eyeliner', 'https://i.pinimg.com/originals/19/7f/94/197f944d3349174642758ade1f03c8c9.jpg'],
    ['EYE2', 'Eyeshadow', 44.99, 'eyeshadow', 'https://www.gosupps.com/media/catalog/product/cache/25/image/1500x/040ec09b1e35df139433887a97daa66f/7/1/71c9oAMDChS._SL1500_.jpg'],
    ['BLU1', 'Peach Blush', 22.99, 'blush', 'https://seraphinebotanicals.com/cdn/shop/products/lychee.jpg?v=1717054185'],
    ['CON1', 'Concealer', 18.99, 'concealer', 'https://assets.myntassets.com/h_200,w_200,c_fill,g_auto/h_1440,q_100,w_1080/v1/assets/images/21462230/2024/2/23/380de538-0249-4c0b-a454-f21a280bc8501708672885896-FACES-CANADA-High-Cover-Concealer-with-Shea-Butter--Vitamin--1.jpg']
], columns=['id', 'name', 'price', 'category', 'image'])

purchases = pd.DataFrame([
    ['U1', 'LIP1'], ['U1', 'FND1'], ['U1', 'MAS1'],
    ['U2', 'LIP2'], ['U2', 'FND2'], ['U2', 'MAS2'],
    ['U3', 'MAS1'], ['U3', 'EYE1'], ['U3', 'EYE2'],
    ['U4', 'FND1'], ['U4', 'CON1'], ['U4', 'LIP1']
], columns=['user', 'product'])

# 3. ROUTES
@app.route('/')
def home():
    items = products.to_dict(orient='records')
    cart_count = len(session.get('cart', []))
    return render_template('index.html', items=items, cart_count=cart_count)

@app.route('/add/<pid>')
def add_to_cart(pid):
    cart = session.get('cart', [])
    cart.append(pid)
    session['cart'] = cart
    return redirect(url_for('home'))

@app.route('/recommend/<pid>')
def recommend(pid):
    # --- COLLABORATIVE FILTERING LOGIC ---
    # Find users who bought this product
    users_who_bought = purchases[purchases['product'] == pid]['user'].unique()
    
    # Find what else those users bought
    other_products = purchases[purchases['user'].isin(users_who_bought) & (purchases['product'] != pid)]
    
    # Get the top 3 most popular products among those users
    rec_ids = other_products['product'].value_counts().head(3).index.tolist()
    
    # If no data found, just suggest any other products
    if not rec_ids:
        recs = products[products['id'] != pid].head(3).to_dict(orient='records')
    else:
        recs = products[products['id'].isin(rec_ids)].to_dict(orient='records')

    items = products.to_dict(orient='records')
    selected_name = products[products['id'] == pid]['name'].values[0]
    cart_count = len(session.get('cart', []))
    return render_template('index.html', items=items, recommendations=recs, selected_name=selected_name, cart_count=cart_count)

@app.route('/cart')
def show_cart():
    cart_ids = session.get('cart', [])
    counts = {}
    for pid in cart_ids:
        counts[pid] = counts.get(pid, 0) + 1
    
    cart_items = []
    total = 0
    for pid, qty in counts.items():
        try:
            p_info = products[products['id'] == pid].iloc[0]
            item_total = p_info['price'] * qty
            total += item_total
            cart_items.append({
                'name': p_info['name'], 
                'price': p_info['price'], 
                'quantity': qty, 
                'item_total': item_total
            })
        except IndexError:
            continue
            
    return render_template('cart.html', items=cart_items, total=total)

# Vercel needs the app variable exported
# ... (all your existing code)


# Ensure your local run block is at the very bottom
@app.route('/checkout')
def checkout():
    # Clear the session cart
    session['cart'] = []
    # You could add logic here to save the order to a database!
    return render_template('checkout.html')

# Ensure your local run block is at the very bottom

# ADD THESE TWO LINES AT THE VERY END:
if __name__ == "__main__":
    app.run(debug=True)