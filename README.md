# FaceStyle

FaceStyle is a fashion recommendation web application built using Python and Flask.

The application uses facial landmarks to estimate a user's face shape during registration and saves the result in the database. Users can then browse men's, women's and unisex fashion collections.

## Features

- User registration using email.
- Live face scanning through the camera.
- Facial landmark detection using MediaPipe.
- Face-shape estimation using facial measurements.
- Saves the estimated face shape in the database.
- Email OTP-based login.
- No need to scan the face again during login.
- Men's, women's and unisex fashion collections.
- Fashion product catalogue with images.
- Product filtering based on the selected collection.

## Technologies Used

**Backend**
- Python
- Flask
- Flask-SQLAlchemy
- Flask-Login
- SQLite

**Face Detection and Data Processing**
- MediaPipe
- OpenCV
- NumPy
- Pandas
- Scikit-learn

**Frontend**
- HTML
- CSS
- JavaScript

**Development and Testing**
- Pytest
- Ruff
- Git and GitHub

## How It Works

1. A user registers with an email address.
2. The application captures an image through the camera.
3. MediaPipe detects facial landmarks.
4. The application estimates the face shape using facial measurements.
5. The estimated face shape is saved in the database.
6. The user logs in using email OTP verification.
7. The user can browse men's, women's or unisex fashion collections.

Note: Face-shape classification is an approximate heuristic based on facial landmarks. It is not a scientifically validated classification.

## Project Structure

```text
FaceStyle/
│
├── app.py
├── database.py
├── face_detection.py
├── recommendation.py
├── requirements.txt
│
├── dataset/
│   ├── products.csv
│   ├── fashion_images/
│   └── extract_fashion_images.py
│
├── models/
│   └── face_landmarker.task
│
├── static/
│   ├── style.css
│   ├── script.js
│   ├── auth.js
│   └── dashboard.js
│
├── templates/
│
└── tests/
    └── test_face_detection.py
```
## Dataset Setup

FaceStyle uses the Fashion Product Images Small dataset from Hugging Face.

Dataset: https://huggingface.co/datasets/ashraq/fashion-product-images-small

The Parquet files are not included in this GitHub repository because of their size.

Download these two files from the dataset's `data` folder:

- `train-00000-of-00002-6cff4c59f91661c3.parquet`
- `train-00001-of-00002-bb459e5ac5f01e71.parquet`

Place both files inside:

```text
dataset/fashion_images/
```

Install dependencies and run the extraction script:

```bash
python dataset/extract_fashion_images.py
```

This generates the product catalogue JSON file and extracts the product images into `static/fashion_images/`.
## Installation

Clone the repository:

```bash
git clone https://github.com/PoornaPradeep123/Face-Style.git
cd Face-Style
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root and configure the required application settings and email credentials.

Make sure the MediaPipe face-landmarker model is available at:

```text
models/face_landmarker.task
```

Also ensure the fashion dataset and extracted images are available in their expected locations.

Run the application:

```bash
python app.py
```

Open the application:

```text
http://127.0.0.1:5000
```

## Running Tests

Run automated tests:

```bash
python -m pytest -v
```

Check code quality:

```bash
ruff check .
```

Check Python formatting:

```bash
ruff format --check .
```

## Project Status

This project is currently under development. New features and improvements are being added.

## Developer

Developed by Murududla Poorna Pradeep

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, testing, and privacy guidelines.

## License

The project code is available under the [MIT license](LICENSE). Third-party datasets and model assets may have separate terms.
