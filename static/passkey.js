
function decodeBase64Url(value) {

    const base64 = value
        .replace(/-/g, "+")
        .replace(/_/g, "/");

    const binary = atob(
        base64 + "=".repeat((4 - base64.length % 4) % 4)
    );

    return Uint8Array.from(
        binary,
        character => character.charCodeAt(0)
    );
}


function encodeBase64Url(buffer) {

    const bytes = new Uint8Array(buffer);

    let binary = "";

    bytes.forEach(byte => {
        binary += String.fromCharCode(byte);
    });

    return btoa(binary)
        .replace(/\+/g, "-")
        .replace(/\//g, "_")
        .replace(/=/g, "");
}


async function registerPasskey() {

    const message = document.getElementById("passkeySetupMessage");
    const button = document.getElementById("registerPasskeyButton");

    if (!message || !button) {
        return;
    }

    if (!window.PublicKeyCredential || !navigator.credentials) {
        message.textContent = "Your browser does not support passkeys.";
        return;
    }

    button.disabled = true;
    message.textContent = "Preparing passkey registration...";

    try {

        const optionsResponse = await fetch(
            "/passkey/register/options",
            { method: "POST" }
        );

        const options = await optionsResponse.json();

        if (!optionsResponse.ok) {
            throw new Error(options.error || "Could not start registration.");
        }

        options.challenge = decodeBase64Url(options.challenge);
        options.user.id = decodeBase64Url(options.user.id);

        options.excludeCredentials = (options.excludeCredentials || [])
            .map(item => ({
                ...item,
                id: decodeBase64Url(item.id)
            }));

        message.textContent =
            "Complete biometric or device verification.";

        const credential = await navigator.credentials.create({
            publicKey: options
        });

        const responseData = {
            id: credential.id,
            rawId: encodeBase64Url(credential.rawId),
            type: credential.type,
            response: {
                attestationObject: encodeBase64Url(
                    credential.response.attestationObject
                ),
                clientDataJSON: encodeBase64Url(
                    credential.response.clientDataJSON
                ),
                transports: credential.response.getTransports
                    ? credential.response.getTransports()
                    : []
            },
            clientExtensionResults:
                credential.getClientExtensionResults(),
            authenticatorAttachment:
                credential.authenticatorAttachment
        };

        const verifyResponse = await fetch(
            "/passkey/register/verify",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(responseData)
            }
        );

        const result = await verifyResponse.json();

        if (!verifyResponse.ok) {
            throw new Error(result.error || "Passkey registration failed.");
        }

        message.textContent = result.message;

    } catch (error) {

        message.textContent =
            error.message || "Could not register passkey.";

    } finally {

        button.disabled = false;
    }
}


const registerPasskeyButton =
    document.getElementById("registerPasskeyButton");

if (registerPasskeyButton) {
    registerPasskeyButton.addEventListener(
        "click",
        registerPasskey
    );
}
