
const recommendationForm = document.getElementById("recommendationForm");
const analyzeButton = document.getElementById("analyzeButton");
const recommendButton = document.getElementById("recommendButton");

const facePhoto = document.getElementById("facePhoto");
const faceShapeInput = document.getElementById("faceShape");
const faceResult = document.getElementById("faceResult");
const statusMessage = document.getElementById("statusMessage");
const resultsContainer = document.getElementById("results");


async function analyzeFace() {

    const photo = facePhoto.files[0];

    if (!photo) {
        faceResult.textContent = "Please select a photo first.";
        return;
    }

    if (!["image/jpeg", "image/png", "image/webp"].includes(photo.type)) {
        faceResult.textContent = "Please upload a JPEG, PNG or WebP image.";
        return;
    }

    if (photo.size > 5 * 1024 * 1024) {
        faceResult.textContent = "Photo must be smaller than 5 MB.";
        return;
    }

    const formData = new FormData();
    formData.append("photo", photo);

    analyzeButton.disabled = true;
    faceResult.textContent = "Analyzing face shape...";

    try {

        const response = await fetch("/analyze-face", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Face analysis failed.");
        }

        faceShapeInput.value = data.face_shape;

        faceResult.textContent =
            "Estimated face shape: " + data.face_shape;

    } catch (error) {

        faceShapeInput.value = "unknown";
        faceResult.textContent = error.message;

    } finally {

        analyzeButton.disabled = false;
    }
}


function displayProducts(products) {

    resultsContainer.innerHTML = "";

    if (!products.length) {
        resultsContainer.textContent =
            "No matching products found. Try changing your filters.";
        return;
    }

    products.forEach(product => {

        const card = document.createElement("div");
        card.className = "product-card";

        const name = document.createElement("h3");
        name.textContent = product.name;

        const category = document.createElement("p");
        category.textContent = "Category: " + product.category;

        const brand = document.createElement("p");
        brand.textContent = "Brand: " + (product.brand || "Not specified");

        const description = document.createElement("p");
        description.textContent = product.description || "";

        const occasion = document.createElement("p");
        occasion.textContent = "Occasion: " + product.occasion;

        const price = document.createElement("p");
        price.className = "product-price";
        price.textContent = "₹" + Number(product.price).toLocaleString("en-IN");

        card.append(
            name,
            category,
            brand,
            description,
            occasion,
            price
        );

        resultsContainer.appendChild(card);
    });
}


async function getRecommendations(event) {

    event.preventDefault();

    statusMessage.textContent = "Finding suitable products...";
    resultsContainer.innerHTML = "";

    recommendButton.disabled = true;

    const preferenceInput =
        document.getElementById("preferences").value;

    const preferences = preferenceInput
        .split(",")
        .map(item => item.trim())
        .filter(item => item.length > 0);

    const priceInput =
        document.getElementById("maxPrice").value;

    const requestData = {
        audience: document.getElementById("audience").value,
        age_group: document.getElementById("ageGroup").value,
        category: document.getElementById("category").value,
        size: document.getElementById("size").value,
        occasion: document.getElementById("occasion").value,
        max_price: priceInput === "" ? null : Number(priceInput),
        preferences: preferences,
        face_shape: faceShapeInput.value
    };

    try {

        const response = await fetch("/recommend", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(requestData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not get recommendations.");
        }

        displayProducts(data);

        statusMessage.textContent =
            data.length + " product(s) found.";

    } catch (error) {

        statusMessage.textContent = error.message;

    } finally {

        recommendButton.disabled = false;
    }
}


analyzeButton.addEventListener("click", analyzeFace);

recommendationForm.addEventListener("submit", getRecommendations);
