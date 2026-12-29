// Decorative icons: the text next to them carries the meaning.
import type { ReactNode } from "react";


function Icon({ children }: { children: ReactNode }) {
    return (
        <svg
            className="icon"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
            focusable="false"
        >
            {children}
        </svg>
    );
}


export function GridIcon() {
    return (
        <Icon>
            <rect x="3" y="3" width="7" height="7" rx="1.5" />
            <rect x="14" y="3" width="7" height="7" rx="1.5" />
            <rect x="3" y="14" width="7" height="7" rx="1.5" />
            <rect x="14" y="14" width="7" height="7" rx="1.5" />
        </Icon>
    );
}


export function PlusCircleIcon() {
    return (
        <Icon>
            <circle cx="12" cy="12" r="9" />
            <path d="M12 8v8M8 12h8" />
        </Icon>
    );
}


export function ExternalLinkIcon() {
    return (
        <Icon>
            <path d="M14 4h6v6" />
            <path d="M20 4 11 13" />
            <path d="M19 14v4a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h4" />
        </Icon>
    );
}
