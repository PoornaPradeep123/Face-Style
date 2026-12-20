
from pathlib import Path
import pyarrow.parquet as pq
from PIL import Image
from io import BytesIO
import json

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "dataset" / "fashion_images"
IMAGE_DIR = BASE_DIR / "static" / "fashion_images"

IMAGE_DIR.mkdir(parents=True, exist_ok=True)

parquet_files = [
    DATA_DIR / "train-00000-of-00002-6cff4c59f91661c3.parquet",
    DATA_DIR / "train-00001-of-00002-bb459e5ac5f01e71.parquet"
]

products = []
saved_count = 0

for parquet_file in parquet_files:
    table = pq.read_table(parquet_file)

    for row in table.to_pylist():
        image_data = row.get("image") or {}
        image_bytes = image_data.get("bytes")

        if not image_bytes:
            continue

        try:
            image = Image.open(BytesIO(image_bytes)).convert("RGB")

            filename = f"{row['id']}.jpg"
            image.save(IMAGE_DIR / filename, "JPEG", quality=90)

            products.append({
                "id": row["id"],
                "name": row.get("productDisplayName", "Fashion product"),
                "gender": row.get("gender", ""),
                "category": row.get("masterCategory", ""),
                "subcategory": row.get("subCategory", ""),
                "article_type": row.get("articleType", ""),
                "colour": row.get("baseColour", ""),
                "image_url": f"/static/fashion_images/{filename}"
            })

            saved_count += 1

        except Exception as error:
            print(f"Skipped product {row.get('id')}: {error}")

with (DATA_DIR / "fashion_products.json").open("w", encoding="utf-8") as file:
    json.dump(products, file, indent=2, ensure_ascii=False)

print(f"Finished! Extracted {saved_count} product images.")
print(f"Images saved in: {IMAGE_DIR}")
