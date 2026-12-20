
# FaceStyle

FaceStyle is a fashion recommendation web application developed using Python and Flask.

The main idea behind this project is to analyse a user's face shape during registration and provide a personalized fashion browsing experience.

## Features

- User registration using email.
- Live face scanning through the camera.
- Face shape detection using MediaPipe.
- Saves the detected face shape.
- Email OTP-based login.
- No need to scan the face again during login.
- Men's fashion collection.
- Women's fashion collection.
- Unisex fashion collection.
- Fashion products with images.
- Automatic product filtering.

## Technologies Used

- Python
- Flask
- HTML
- CSS
- JavaScript
- SQLite
- MediaPipe
- OpenCV
- NumPy
- Pandas
- Scikit-learn

## How It Works

1. A user registers with an email address.
2. The application captures a face image using the camera.
3. MediaPipe detects facial landmarks.
4. The application estimates the face shape.
5. The estimated face shape is saved in the database.
6. The user logs in using email OTP verification.
7. The user can explore men's, women's or unisex fashion collections.

## Installation

Clone the repository:

```bash
git clone https://github.com/PoornaPradeep123/FaceStyle.git
cd FaceStyle
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file and configure the required application settings and email credentials.

Run the application:

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Project Status

This project is currently under development.

## Developer

Developed by murududla poorna pradeep
