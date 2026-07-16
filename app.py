import streamlit as st
from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId

# --- 1. Custom CSS for a Tailwind-like UI ---
def inject_custom_css():
    st.markdown("""
        <style>
        /* Main background and fonts */
        .stApp {
            background-color: #f8fafc;
            font-family: 'Inter', sans-serif;
        }
        /* Style the main containers (Cards) */
        div[data-testid="stVerticalBlock"] > div[style*="flex-direction: column;"] > div[data-testid="stVerticalBlock"] {
            background-color: white;
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            border: 1px solid #e2e8f0;
            margin-bottom: 1rem;
        }
        /* Buttons */
        .stButton > button {
            background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
            color: white;
            border-radius: 8px;
            border: none;
            padding: 0.5rem 1rem;
            font-weight: 600;
            transition: all 0.3s ease;
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3);
            color: white;
        }
        /* Header styling */
        h1, h2, h3 {
            color: #1e293b;
            font-weight: 700;
        }
        /* Inputs and Textareas */
        .stTextInput>div>div>input, .stTextArea>div>div>textarea {
            border-radius: 8px;
            border: 1px solid #cbd5e1;
            background-color: #f8fafc;
        }
        .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
            border-color: #6366f1;
            box-shadow: 0 0 0 1px #6366f1;
        }
        /* Tab styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 2rem;
        }
        .stTabs [data-baseweb="tab"] {
            height: 3rem;
            border-radius: 8px 8px 0 0;
        }
        </style>
    """, unsafe_allow_html=True)

# --- 2. Database Connection ---
@st.cache_resource
def get_database():
    client = MongoClient("mongodb://localhost:27017/")
    return client['online_blogging_system']

db = get_database()

st.set_page_config(page_title="Modern Blog App", page_icon="✨", layout="wide")
inject_custom_css()

# --- 3. Session State Initialization ---
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None
if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "Login"

# --- 4. Sidebar: Smart Authentication ---
st.sidebar.title(" Blog Space")

# If NOT logged in, show toggleable Login/Register forms
if not st.session_state.user_id:
    st.sidebar.markdown("Join the community to share your thoughts.")
    
    # Toggle between Login and Register
    st.session_state.auth_mode = st.sidebar.radio("Choose Action", ["Login", "Register"], horizontal=True)
    
    if st.session_state.auth_mode == "Register":
        with st.sidebar.form("register_form"):
            st.subheader("Create an Account")
            new_username = st.text_input("Username")
            new_email = st.text_input("Email")
            new_password = st.text_input("Password", type="password")
            submit_register = st.form_submit_button("Register ")
            
            if submit_register:
                if db.users.find_one({"username": new_username}):
                    st.error("Username already exists!")
                elif db.users.find_one({"email": new_email}):
                    st.error("Email already registered!")
                else:
                    db.users.insert_one({
                        "username": new_username,
                        "email": new_email,
                        "password": new_password,
                        "role": "user",
                        "created_at": datetime.now()
                    })
                    st.success("Registration successful! Please switch to Login.")
                    
    elif st.session_state.auth_mode == "Login":
        with st.sidebar.form("login_form"):
            st.subheader("Welcome Back")
            login_username = st.text_input("Username")
            login_password = st.text_input("Password", type="password")
            submit_login = st.form_submit_button("Log In ")
            
            if submit_login:
                user = db.users.find_one({"username": login_username, "password": login_password})
                if user:
                    st.session_state.user_id = str(user['_id'])
                    st.session_state.username = user['username']
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

# If LOGGED IN, hide forms and show user controls
else:
    st.sidebar.success("Authentication Active")
    st.sidebar.markdown(f"###  Hello, **{st.session_state.username}**!")
    st.sidebar.markdown("You are currently logged in.")
    if st.sidebar.button("Log Out "):
        st.session_state.user_id = None
        st.session_state.username = None
        st.rerun()

# --- 5. Main App Tabs ---
if not st.session_state.user_id:
    st.warning(" Please log in or register from the sidebar to create posts and interact with the community.")

tabs = st.tabs(["🌐 Main Feed", "✍️ Create Post", "👤 My Profile"])

# --- TAB 1: Main Feed ---
with tabs[0]:
    st.header("Latest Updates")
    posts = db.posts.find({"status": "published"}).sort("created_at", -1)
    
    for post in posts:
        # Wrap each post in a styled container
        with st.container():
            st.subheader(post['title'])
            st.markdown(f"*{post['created_at'].strftime('%B %d, %Y')}* • Authored by **{post.get('author_username', 'Unknown')}**")
            st.markdown("---")
            st.write(post['content'])
            
            if post.get('tags'):
                st.markdown(f"**Tags:** `{'` `'.join(post['tags'])}`")
                
            c1, c2, c3 = st.columns([1, 1, 4])
            c1.markdown(f"👍 **{post.get('like_count', 0)}**")
            c2.markdown(f"💬 **{post.get('comment_count', 0)}**")
            
            if st.session_state.user_id:
                liked = db.likes.find_one({"user_id": ObjectId(st.session_state.user_id), "post_id": post['_id']})
                if c1.button("Unlike 👎" if liked else "Like 👍", key=f"like_{post['_id']}"):
                    if liked:
                        db.likes.delete_one({"_id": liked['_id']})
                        db.posts.update_one({"_id": post['_id']}, {"$inc": {"like_count": -1}})
                    else:
                        db.likes.insert_one({"user_id": ObjectId(st.session_state.user_id), "post_id": post['_id']})
                        db.posts.update_one({"_id": post['_id']}, {"$inc": {"like_count": 1}})
                    st.rerun()
                
                with st.expander("Show Comments "):
                    comments = db.comments.find({"post_id": post['_id']}).sort("created_at", 1)
                    for comment in comments:
                        c_user = db.users.find_one({"_id": comment["user_id"]})
                        c_username = c_user["username"] if c_user else "Unknown"
                        st.info(f"**{c_username}:** {comment['content']}")
                    
                    new_comment = st.text_input("Add a comment...", key=f"comment_in_{post['_id']}")
                    if st.button("Reply", key=f"comment_btn_{post['_id']}"):
                        if new_comment:
                            db.comments.insert_one({
                                "post_id": post['_id'],
                                "user_id": ObjectId(st.session_state.user_id),
                                "content": new_comment,
                                "created_at": datetime.now()
                            })
                            db.posts.update_one({"_id": post['_id']}, {"$inc": {"comment_count": 1}})
                            st.rerun()

# --- TAB 2: Create Post ---
with tabs[1]:
    if st.session_state.user_id:
        st.header("Draft a New Article")
        with st.container():
            title = st.text_input("Catchy Title")
            content = st.text_area("What's on your mind?", height=250)
            tags = st.text_input("Tags (comma separated)")
            status = st.selectbox("Status", ["published", "draft"])
            
            if st.button("Publish Your Post "):
                if title and content:
                    tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
                    new_post = {
                        "author_id": ObjectId(st.session_state.user_id),
                        "author_username": st.session_state.username,
                        "title": title,
                        "content": content,
                        "status": status,
                        "tags": tag_list,
                        "created_at": datetime.now(),
                        "like_count": 0,
                        "comment_count": 0
                    }
                    db.posts.insert_one(new_post)
                    
                    # Popups and Notifications
                    st.toast(f" Your post '{title}' has been {status} successfully! ")
                    if status == "published":
                        st.balloons() # Visual celebration
                        
                else:
                    st.error("Title and content cannot be empty.")
    else:
        st.info("Log in to start writing.")

# --- TAB 3: My Profile Details ---
with tabs[2]:
    if st.session_state.user_id:
        # Fetch detailed user info
        user_info = db.users.find_one({"_id": ObjectId(st.session_state.user_id)})
        
        # Display Profile Card
        st.header("👤 Your Profile ")
        with st.container():
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Username:** {user_info['username']}")
                st.markdown(f"**Email:** {user_info['email']}")
            with col2:
                st.markdown(f"**Account Role:** {user_info.get('role', 'User').capitalize()}")
                join_date = user_info.get('created_at', datetime.now()).strftime('%B %d, %Y')
                st.markdown(f"**Member Since:** {join_date}")

        st.divider()
        
        # Display User's Post History
        st.subheader(" Your Post History")
        user_posts = db.posts.find({"author_id": ObjectId(st.session_state.user_id)}).sort("created_at", -1)
        post_count = 0
        for post in user_posts:
            post_count += 1
            with st.expander(f" {post['title']} - [{post['status'].upper()}]"):
                st.write(post['content'])
                if st.button("Delete Post", key=f"del_{post['_id']}"):
                    db.posts.delete_one({"_id": post['_id']})
                    db.likes.delete_many({"post_id": post['_id']})
                    db.comments.delete_many({"post_id": post['_id']})
                    st.toast("Post deleted forever.", icon="🗑️")
                    st.rerun()
                    
        if post_count == 0:
            st.info("You haven't authored any posts yet. Head over to the Create tab!")
    else:
        st.info("Log in to view your profile.")