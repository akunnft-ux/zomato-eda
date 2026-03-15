import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os

st.set_page_config(page_title="Zomato Restaurant EDA", layout="wide", page_icon="🍽️")

# =============================================
# LOAD & FLATTEN ZOMATO JSON
# =============================================
@st.cache_data
def load_json(path='/app/data/input.json'):
    if not os.path.exists(path):
        st.warning("📁 Taruh file JSON di `./data/input.json`!")
        return None

    try:
        with open(path, 'r', encoding='utf-8') as f:
            raw = json.load(f)

        # Handle: bisa list of pages atau single object
        if isinstance(raw, list):
            all_restaurants = []
            for page in raw:
                if 'restaurants' in page:
                    all_restaurants.extend(page['restaurants'])
        elif isinstance(raw, dict) and 'restaurants' in raw:
            all_restaurants = raw['restaurants']
        else:
            st.error("Format JSON tidak dikenali. Ekspektasi: list of {restaurants: []}")
            return None

        # Flatten setiap restaurant
        rows = []
        for item in all_restaurants:
            r = item.get('restaurant', item)
            row = {
                # Basic Info
                'id'                    : r.get('id', ''),
                'name'                  : r.get('name', ''),
                'cuisines'              : r.get('cuisines', ''),
                'price_range'           : r.get('price_range', None),
                'average_cost_for_two'  : r.get('average_cost_for_two', None),
                'currency'              : r.get('currency', ''),
                'has_online_delivery'   : r.get('has_online_delivery', None),
                'has_table_booking'     : r.get('has_table_booking', None),
                'is_delivering_now'     : r.get('is_delivering_now', None),
                'switch_to_order_menu'  : r.get('switch_to_order_menu', None),

                # Location
                'address'               : r.get('location', {}).get('address', ''),
                'locality'              : r.get('location', {}).get('locality', ''),
                'city'                  : r.get('location', {}).get('city', ''),
                'city_id'               : r.get('location', {}).get('city_id', None),
                'latitude'              : r.get('location', {}).get('latitude', None),
                'longitude'             : r.get('location', {}).get('longitude', None),
                'zipcode'               : r.get('location', {}).get('zipcode', ''),
                'country_id'            : r.get('location', {}).get('country_id', None),

                # Rating
                'aggregate_rating'      : r.get('user_rating', {}).get('aggregate_rating', None),
                'rating_text'           : r.get('user_rating', {}).get('rating_text', ''),
                'votes'                 : r.get('user_rating', {}).get('votes', None),
            }
            rows.append(row)

        df = pd.DataFrame(rows)

        # Fix types
        df['aggregate_rating']      = pd.to_numeric(df['aggregate_rating'], errors='coerce')
        df['votes']                 = pd.to_numeric(df['votes'], errors='coerce')
        df['latitude']              = pd.to_numeric(df['latitude'], errors='coerce')
        df['longitude']             = pd.to_numeric(df['longitude'], errors='coerce')
        df['average_cost_for_two']  = pd.to_numeric(df['average_cost_for_two'], errors='coerce')

        st.success(f"✅ Loaded {len(df)} restaurants, {len(df.columns)} columns!")
        return df

    except Exception as e:
        st.error(f"❌ Error: {e}")
        return None

# =============================================
# LOAD DATA
# =============================================
df = load_json()

if df is not None and not df.empty:

    st.title("🍽️ Zomato Restaurant Dashboard")
    st.caption("Auto EDA + Cleaning dari Zomato JSON Dataset")

    # =============================================
    # INFO CARDS
    # =============================================
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("🍴 Restaurants",     len(df))
    c2.metric("🏙️ Cities",          df['city'].nunique())
    c3.metric("🍜 Cuisine Types",   df['cuisines'].nunique())
    c4.metric("⚠️ Missing Cells",   int(df.isnull().sum().sum()))
    c5.metric("📋 Duplicates",      int(df.duplicated(subset=['id']).sum()))

    # =============================================
    # SIDEBAR: FILTER + CLEAN + EXPORT
    # =============================================
    st.sidebar.title("🎛️ Filter & Clean")

    # --- Filter by City ---
    cities = ['All'] + sorted(df['city'].dropna().unique().tolist())
    selected_city = st.sidebar.selectbox("🏙️ Filter by City", cities)
    if selected_city != 'All':
        df = df[df['city'] == selected_city]

    # --- Filter by Rating ---
    min_rating = st.sidebar.slider("⭐ Min Rating", 0.0, 5.0, 0.0, 0.1)
    df = df[df['aggregate_rating'].fillna(0) >= min_rating]

    # --- Filter by Price Range ---
    price_range = st.sidebar.multiselect(
        "💰 Price Range (1=cheap, 4=expensive)",
        options=[1, 2, 3, 4],
        default=[1, 2, 3, 4]
    )
    if price_range:
        df = df[df['price_range'].isin(price_range)]

    st.sidebar.markdown("---")

    # --- Clean ---
    st.sidebar.subheader("🧹 Cleaning")
    if st.sidebar.button("Remove Duplicate Restaurants"):
        df = df.drop_duplicates(subset=['id']).reset_index(drop=True)
        st.cache_data.clear()
        st.rerun()

    if st.sidebar.button("Drop Rows with Null Rating"):
        df = df.dropna(subset=['aggregate_rating']).reset_index(drop=True)
        st.cache_data.clear()
        st.rerun()

    st.sidebar.markdown("---")

    # --- Export ---
    st.sidebar.subheader("💾 Export")
    csv_data  = df.to_csv(index=False).encode('utf-8')
    json_data = df.to_json(orient='records', indent=2).encode('utf-8')
    st.sidebar.download_button("📥 Download CSV",  csv_data,  "zomato_cleaned.csv",  "text/csv")
    st.sidebar.download_button("📥 Download JSON", json_data, "zomato_cleaned.json", "application/json")

    # =============================================
    # TABS
    # =============================================
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Preview & Info",
        "📈 Charts & Insights",
        "🗺️ Map",
        "🔍 Deep Dive"
    ])

    # =============================================
    # TAB 1: PREVIEW & INFO
    # =============================================
    with tab1:
        st.subheader("Data Preview")
        st.dataframe(df.head(100), use_container_width=True)

        st.subheader("📊 Column Info")
        col_info = pd.DataFrame({
            "Column"    : df.columns,
            "Type"      : df.dtypes.values,
            "Missing"   : df.isnull().sum().values,
            "Missing %" : (df.isnull().sum().values / len(df) * 100).round(2),
            "Unique"    : [df[col].nunique() for col in df.columns],
            "Sample"    : [str(df[col].dropna().iloc[0]) if not df[col].dropna().empty else 'N/A' for col in df.columns]
        })
        st.dataframe(col_info, use_container_width=True)

        st.subheader("📊 Numeric Stats")
        st.dataframe(df.describe(), use_container_width=True)

    # =============================================
    # TAB 2: CHARTS & INSIGHTS
    # =============================================
    with tab2:
        col_left, col_right = st.columns(2)

        # Top Cuisines
        with col_left:
            st.subheader("🍜 Top 10 Cuisines")
            top_cuisines = (
                df['cuisines']
                .str.split(', ')
                .explode()
                .value_counts()
                .head(10)
                .reset_index()
            )
            top_cuisines.columns = ['Cuisine', 'Count']
            fig_cuisine = px.bar(
                top_cuisines, x='Count', y='Cuisine',
                orientation='h', title="Top 10 Cuisines",
                color='Count', color_continuous_scale='Blues'
            )
            st.plotly_chart(fig_cuisine, use_container_width=True)

        # Top Cities
        with col_right:
            st.subheader("🏙️ Top 10 Cities by Restaurants")
            top_cities = df['city'].value_counts().head(10).reset_index()
            top_cities.columns = ['City', 'Count']
            fig_city = px.bar(
                top_cities, x='City', y='Count',
                title="Top 10 Cities",
                color='Count', color_continuous_scale='Oranges'
            )
            st.plotly_chart(fig_city, use_container_width=True)

        col_left2, col_right2 = st.columns(2)

        # Rating Distribution
        with col_left2:
            st.subheader("⭐ Rating Distribution")
            fig_rating = px.histogram(
                df.dropna(subset=['aggregate_rating']),
                x='aggregate_rating', nbins=20,
                title="Rating Distribution",
                color_discrete_sequence=['#636EFA']
            )
            st.plotly_chart(fig_rating, use_container_width=True)

        # Price Range Pie
        with col_right2:
            st.subheader("💰 Price Range Distribution")
            price_count = df['price_range'].value_counts().reset_index()
            price_count.columns = ['Price Range', 'Count']
            price_count['Label'] = price_count['Price Range'].map({
                1: '1 - Budget',
                2: '2 - Moderate',
                3: '3 - Expensive',
                4: '4 - Premium'
            })
            fig_price = px.pie(
                price_count, names='Label', values='Count',
                title="Price Range Split"
            )
            st.plotly_chart(fig_price, use_container_width=True)

        # Avg Cost vs Rating Scatter
        st.subheader("💸 Avg Cost for Two vs Rating")
        fig_scatter = px.scatter(
            df.dropna(subset=['aggregate_rating', 'average_cost_for_two']),
            x='average_cost_for_two',
            y='aggregate_rating',
            color='price_range',
            hover_name='name',
            hover_data=['city', 'cuisines'],
            title="Cost vs Rating (hover untuk detail!)",
            labels={
                'average_cost_for_two': 'Avg Cost for Two',
                'aggregate_rating'    : 'Rating'
            }
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

        # Online Delivery vs Table Booking
        col_left3, col_right3 = st.columns(2)
        with col_left3:
            st.subheader("🚀 Online Delivery")
            delivery_count = df['has_online_delivery'].map({0: 'No', 1: 'Yes'}).value_counts().reset_index()
            delivery_count.columns = ['Delivery', 'Count']
            fig_delivery = px.pie(delivery_count, names='Delivery', values='Count', title="Has Online Delivery?")
            st.plotly_chart(fig_delivery, use_container_width=True)

        with col_right3:
            st.subheader("📅 Table Booking")
            booking_count = df['has_table_booking'].map({0: 'No', 1: 'Yes'}).value_counts().reset_index()
            booking_count.columns = ['Booking', 'Count']
            fig_booking = px.pie(booking_count, names='Booking', values='Count', title="Has Table Booking?")
            st.plotly_chart(fig_booking, use_container_width=True)

    # =============================================
    # TAB 3: MAP
    # =============================================
    with tab3:
        st.subheader("🗺️ Restaurant Map")
        map_df = df.dropna(subset=['latitude', 'longitude'])
        if not map_df.empty:
            fig_map = px.scatter_mapbox(
                map_df,
                lat='latitude',
                lon='longitude',
                hover_name='name',
                hover_data=['city', 'cuisines', 'aggregate_rating', 'average_cost_for_two'],
                color='aggregate_rating',
                size='average_cost_for_two',
                color_continuous_scale='RdYlGn',
                zoom=2,
                title="Restaurant Locations (color=rating, size=cost)"
            )
            fig_map.update_layout(mapbox_style='open-street-map')
            st.plotly_chart(fig_map, use_container_width=True)
        else:
            st.info("Tidak ada data lat/long yang valid untuk ditampilkan.")

    # =============================================
    # TAB 4: DEEP DIVE
    # =============================================
    with tab4:
        st.subheader("🔍 Search Restaurant")
        search = st.text_input("Cari nama restaurant...")
        if search:
            result = df[df['name'].str.contains(search, case=False, na=False)]
            st.dataframe(result, use_container_width=True)

        st.subheader("📊 Avg Rating per City (Top 15)")
        avg_rating_city = (
            df.groupby('city')['aggregate_rating']
            .mean()
            .sort_values(ascending=False)
            .head(15)
            .reset_index()
        )
        fig_avg = px.bar(
            avg_rating_city, x='city', y='aggregate_rating',
            title="Avg Rating per City",
            color='aggregate_rating',
            color_continuous_scale='Greens'
        )
        st.plotly_chart(fig_avg, use_container_width=True)

        st.subheader("🏆 Top 10 Highest Rated Restaurants")
        top_rated = (
            df.sort_values('aggregate_rating', ascending=False)
            [['name', 'city', 'cuisines', 'aggregate_rating', 'votes', 'average_cost_for_two']]
            .head(10)
        )
        st.dataframe(top_rated, use_container_width=True)

        st.subheader("💰 Most Expensive Cities (Avg Cost for Two)")
        expensive_cities = (
            df.groupby('city')['average_cost_for_two']
            .mean()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )
        fig_exp = px.bar(
            expensive_cities, x='city', y='average_cost_for_two',
            title="Most Expensive Cities",
            color='average_cost_for_two',
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig_exp, use_container_width=True)

else:
    st.markdown("""
    ## 🚀 Quick Start
    1. Taruh **Zomato JSON** di `./data/input.json`
    2. `docker-compose up --build`
    3. Buka **localhost:8501**
    """)
