# Blog Platform with MongoDB

A full-stack blogging platform built with Streamlit and MongoDB. The system supports user registration and session-based authentication, followed by full CRUD operations on blog posts within a clean, custom-styled interface.

Built as a mini-project for the Database Management Systems course (B.E. Computer Science, SSN College of Engineering).

---

## Problem Statement

This project demonstrates practical NoSQL database design using MongoDB as the backend for a multi-user content management system. The application models two primary collections — Users and Posts — and implements real-world operations including authentication, document creation, retrieval, update, and deletion.

---

## Features

- User registration with duplicate-check validation
- Session-based authentication with login and logout flow
- Create, read, update, and delete blog posts per authenticated user
- Timestamped post records stored in MongoDB
- Custom CSS styling for a modern, card-based UI layout
- Tab-based navigation between blog feed and post management

---

## Tech Stack

| Component | Technology |
|---|---|
| Application Framework | Streamlit |
| Database | MongoDB (local instance) |
| Database Driver | PyMongo |
| Language | Python 3.x |

---

## Project Structure

```
blog-platform-mongodb/
|-- app.py        # Full application (database layer + Streamlit UI)
|-- README.md
```

---

## Prerequisites

- Python 3.8 or higher
- MongoDB installed and running locally on port 27017

To install MongoDB: https://www.mongodb.com/try/download/community

---

## Installation and Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/krish-starcollab/blog-platform-mongodb.git
   cd blog-platform-mongodb
   ```

2. Install required packages:
   ```bash
   pip install streamlit pymongo
   ```

3. Ensure MongoDB is running locally:
   ```bash
   mongod
   ```

4. Run the application:
   ```bash
   streamlit run app.py
   ```

5. Open the browser at `http://localhost:8501`

---

## Database Design

### Collection: `users`

| Field | Type | Description |
|---|---|---|
| `_id` | ObjectId | Auto-generated primary key |
| `username` | String | Unique username |
| `email` | String | User email address |
| `password` | String | User password |

### Collection: `posts`

| Field | Type | Description |
|---|---|---|
| `_id` | ObjectId | Auto-generated primary key |
| `title` | String | Blog post title |
| `content` | String | Blog post body |
| `author` | String | Username of the post creator |
| `created_at` | DateTime | Timestamp of post creation |

---

## Usage

1. Launch the application and use the sidebar to register a new account.
2. Log in with your credentials. The session persists within the browser tab.
3. Create new blog posts using the post creation form.
4. View all published posts in the main feed.
5. Edit or delete your own posts using the action controls on each post card.
6. Log out using the sidebar logout button.

---

## Course Context

- **Subject**: Database Management Systems
- **Institution**: SSN College of Engineering, Chennai
- **Program**: B.E. Computer Science Engineering, Third Year
