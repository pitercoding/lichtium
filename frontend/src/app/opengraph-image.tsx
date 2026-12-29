import { ImageResponse } from "next/og";

import { SITE_NAME } from "@/lib/site";


export const alt = `${SITE_NAME}: tech news summarized by AI`;

export const size = {
    width: 1200,
    height: 630,
};

export const contentType = "image/png";


export default function OpengraphImage() {
    return new ImageResponse(
        (
            <div
                style={{
                    width: "100%",
                    height: "100%",
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "center",
                    padding: 96,
                    background: "#0f1115",
                    color: "#e7e9ee",
                    borderBottom: "16px solid #fbbf24",
                }}
            >
                <div style={{ display: "flex", fontSize: 120 }}>
                    {SITE_NAME}
                </div>

                <div style={{ display: "flex", fontSize: 44, color: "#9aa3b2" }}>
                    Tech news summarized by AI
                </div>
            </div>
        ),
        size,
    );
}
