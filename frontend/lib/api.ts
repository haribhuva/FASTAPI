export interface LoginRequest {
    username: string;
    password: string;
}

export interface LoginResponse {
    success: boolean;
    message: string;
}

export async function loginUser(
    credentials: LoginRequest
): Promise<LoginResponse> {

    const response = await fetch("/api/login", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(credentials),
    });

    const data: unknown = await response.json();

    if (!response.ok) {
        let message = "Login failed";
        if (typeof data === "object" && data !== null) {
            if ("message" in data && typeof data.message === "string") {
                message = data.message;
            } else if ("detail" in data && typeof data.detail === "string") {
                message = data.detail;
            }
        }
        throw new Error(message);
    }

    if (
        typeof data !== "object" ||
        data === null ||
        !("success" in data) ||
        data.success !== true ||
        !("message" in data) ||
        typeof data.message !== "string"
    ) {
        throw new Error("Invalid login response");
    }

    return { success: data.success, message: data.message };
}
