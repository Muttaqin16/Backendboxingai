
# Cara Running Backend

uvicorn app:app --reload

# Jumlah Method

> POST = 4
> GET = 5
> PUT = 2
> DELETE = 2

# Daftar User [POST]

http://127.0.0.1:8000/api/auth/register

{
  "user_name": "Muttaqin",
  "user_email": "muttaqin@gmail.com",
  "user_password": "password123"
}

# Cek Semua User [GET]

http://127.0.0.1:8000/api/users

# Update User [PUT]

http://127.0.0.1:8000/api/users/1

{
  "user_name": "Rika",
  "user_email": "rika@gmail.com",
  "user_password": "password123"
}

# Delete User [DELETE]

http://127.0.0.1:8000/api/users/1

