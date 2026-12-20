
// FACESTYLE AUTHENTICATION

const registerForm = document.getElementById("registerForm");
const loginForm = document.getElementById("loginForm");

const registerMessage = document.getElementById("registerMessage");
const loginMessage = document.getElementById("loginMessage");


// =====================================
// REGISTRATION WITH LIVE FACE CAMERA
// =====================================

if (registerForm) {

    const emailInput = document.getElementById("email");
    const faceCamera = document.getElementById("faceCamera");
    const faceCanvas = document.getElementById("faceCanvas");
    const startCameraButton = document.getElementById("startCameraButton");
    const registerButton = document.getElementById("registerButton");
    const faceMessage = document.getElementById("registrationFaceMessage");

    let cameraStream = null;

    if (
        !emailInput ||
        !faceCamera ||
        !faceCanvas ||
        !startCameraButton ||
        !registerButton ||
        !registerMessage ||
        !faceMessage
    ) {
        console.error("Registration HTML elements are missing.");
    } else {

        // START CAMERA
        startCameraButton.addEventListener("click", async function () {

            try {

                cameraStream = await navigator.mediaDevices.getUserMedia({
                    video: {
                        facingMode: "user",
                        width: { ideal: 640 },
                        height: { ideal: 480 }
                    },
                    audio: false
                });

                faceCamera.srcObject = cameraStream;
                await faceCamera.play();

                startCameraButton.disabled = true;
                startCameraButton.textContent = "Camera Ready";

                registerButton.disabled = false;

                faceMessage.textContent =
                    "Camera ready. Look directly at the camera.";

            } catch (error) {

                faceMessage.textContent =
                    "Camera error: " + error.message;
            }
        });


        // REGISTER USER
        registerForm.addEventListener("submit", async function (event) {

            event.preventDefault();

            const email = emailInput.value.trim().toLowerCase();

            if (!email) {
                registerMessage.textContent = "Enter your email address.";
                return;
            }

            if (!cameraStream || !faceCamera.videoWidth) {
                registerMessage.textContent =
                    "Please start the camera first.";
                return;
            }

            registerButton.disabled = true;
            registerMessage.textContent = "Checking your face...";

            try {

                faceCanvas.width = faceCamera.videoWidth;
                faceCanvas.height = faceCamera.videoHeight;

                const context = faceCanvas.getContext("2d");

                context.drawImage(
                    faceCamera,
                    0,
                    0,
                    faceCanvas.width,
                    faceCanvas.height
                );

                const photoBlob = await new Promise(resolve => {
                    faceCanvas.toBlob(resolve, "image/jpeg", 0.9);
                });

                if (!photoBlob) {
                    throw new Error("Could not capture face.");
                }

                const formData = new FormData();

                // Only email and face photo are submitted.
                formData.append("email", email);
                formData.append("photo", photoBlob, "face-scan.jpg");

                const response = await fetch("/register", {
                    method: "POST",
                    body: formData
                });

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(
                        result.error || "Registration failed."
                    );
                }

                registerMessage.textContent = result.message;

                // Stop camera after successful registration.
                if (cameraStream) {
                    cameraStream.getTracks().forEach(track => track.stop());
                    cameraStream = null;
                }

                if (result.redirect) {
                    window.location.href = result.redirect;
                }

            } catch (error) {

                registerMessage.textContent = error.message;

            } finally {

                registerButton.disabled = false;
            }
        });

        // Stop camera when leaving the page.
        window.addEventListener("pagehide", function () {

            if (cameraStream) {
                cameraStream.getTracks().forEach(track => track.stop());
                cameraStream = null;
            }
        });
    }
}


// =====================================
// EMAIL OTP LOGIN
// =====================================

if (loginForm) {

    const emailInput = document.getElementById("email");
    const otpSection = document.getElementById("otpSection");
    const otpInput = document.getElementById("otp");
    const loginButton = document.getElementById("loginButton");
    const verifyOtpButton = document.getElementById("verifyOtpButton");

    let otpRequested = false;

    if (
        !emailInput ||
        !otpSection ||
        !otpInput ||
        !loginButton ||
        !verifyOtpButton ||
        !loginMessage
    ) {
        console.error("Login HTML elements are missing.");
    } else {

        // SEND OTP
        loginForm.addEventListener("submit", async function (event) {

            event.preventDefault();

            const email = emailInput.value.trim().toLowerCase();

            if (!email) {
                loginMessage.textContent = "Enter your email address.";
                return;
            }

            loginButton.disabled = true;
            loginMessage.textContent = "Sending verification code...";

            try {

                const response = await fetch("/login", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ email })
                });

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(
                        result.error || "Could not send OTP."
                    );
                }

                otpRequested = true;
                otpSection.hidden = false;

                loginMessage.textContent =
                    result.message || "Check your email for the OTP.";

            } catch (error) {

                loginMessage.textContent = error.message;

            } finally {

                loginButton.disabled = false;
            }
        });


        // VERIFY OTP
        verifyOtpButton.addEventListener("click", async function () {

            if (!otpRequested) {
                loginMessage.textContent = "Request an OTP first.";
                return;
            }

            const email = emailInput.value.trim().toLowerCase();
            const otp = otpInput.value.trim();

            if (!/^\d{6}$/.test(otp)) {
                loginMessage.textContent =
                    "Enter a valid six-digit OTP.";
                return;
            }

            verifyOtpButton.disabled = true;
            loginMessage.textContent = "Verifying OTP...";

            try {

                const response = await fetch("/login/verify-otp", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        email: email,
                        otp: otp
                    })
                });

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(
                        result.error || "OTP verification failed."
                    );
                }

                loginMessage.textContent = "Login successful!";

                if (result.redirect) {
                    window.location.href = result.redirect;
                }

            } catch (error) {

                loginMessage.textContent = error.message;

            } finally {

                verifyOtpButton.disabled = false;
            }
        });
    }
}
