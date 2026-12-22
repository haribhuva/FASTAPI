import { NextRequest, NextResponse } from "next/server";

export async function POST(request: NextRequest) {
    const body: unknown = await request.json().catch(() => null);

    if (
        typeof body !== "object" ||
        body === null ||
        !("username" in body) ||
        !("password" in body) ||
        typeof body.username !== "string" ||
        typeof body.password !== "string" ||
        !body.username.trim() ||
        !body.password
    ) {
        return NextResponse.json(
            { success: false, message: "Username and password are required" },
            { status: 400 }
        );
    }

    let response: Response;
    try {
        response = await fetch(
            `${process.env.BACKEND_URL ?? "http://localhost:8003"}/login`,
            {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    username: body.username,
                    password: body.password,
                }),
            }
        );
    } catch {
        return NextResponse.json(
            { success: false, message: "Backend is unavailable" },
            { status: 502 }
        );
    }

    try {
        return NextResponse.json(await response.json(), { status: response.status });
    } catch {
        return NextResponse.json(
            { success: false, message: "Backend returned an invalid response" },
            { status: 502 }
        );
    }
}