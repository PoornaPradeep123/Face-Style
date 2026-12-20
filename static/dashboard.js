
document.addEventListener("DOMContentLoaded", () => {

    const productsContainer =
        document.getElementById("recommendedProducts");

    const message =
        document.getElementById("recommendationMessage");

    const preferenceSelect =
        document.getElementById("fashionPreference");

    const applyButton =
        document.getElementById("applyFashionPreference");

    const logoutForm =
        document.getElementById("logoutForm");


    // Load selected fashion collection from Flask.
    async function loadFashionProducts(preference) {

        message.textContent = "Loading fashion products...";
        productsContainer.innerHTML = "";
        applyButton.disabled = true;

        try {

            const response = await fetch(
                `/fashion-catalogue?preference=${encodeURIComponent(preference)}`
            );

            const products = await response.json();

            if (!response.ok || !Array.isArray(products)) {
                throw new Error(
                    products.error || "Unable to load fashion products."
                );
            }

            if (products.length === 0) {
                message.textContent =
                    `No ${preference} fashion products found.`;
                return;
            }

            message.textContent =
                `${products.length} ${preference} fashion products loaded.`;

            products.forEach(product => {

                const card = document.createElement("div");
                card.className = "product-card";

                const image = document.createElement("img");
                image.src = product.image_url;
                image.alt = product.name || "Fashion product";
                image.loading = "lazy";
                image.onerror = () => image.remove();

                card.appendChild(image);

                const name = document.createElement("h3");
                name.textContent =
                    product.name || "Fashion product";

                card.appendChild(name);

                const category = document.createElement("p");
                category.textContent =
                    `${product.category || ""} ${product.subcategory || ""}`.trim();

                card.appendChild(category);

                const colour = document.createElement("p");
                colour.textContent = product.colour
                    ? `Colour: ${product.colour}`
                    : "";

                card.appendChild(colour);

                productsContainer.appendChild(card);
            });

        } catch (error) {

            message.textContent = error.message;

        } finally {

            applyButton.disabled = false;
        }
    }


    // Show selected collection.
    applyButton.addEventListener("click", () => {
        loadFashionProducts(preferenceSelect.value);
    });


    // Logout.
    if (logoutForm) {

        logoutForm.addEventListener("submit", async event => {

            event.preventDefault();

            try {

                const response = await fetch("/logout", {
                    method: "POST"
                });

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(result.error || "Logout failed.");
                }

                if (result.redirect) {
                    window.location.href = result.redirect;
                }

            } catch (error) {

                message.textContent = error.message;
            }
        });
    }


    // Automatically load the default collection.
    loadFashionProducts(preferenceSelect.value);

});
